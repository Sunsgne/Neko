// Package worker implements background job loops for the Neko worker process.
package worker

import (
	"context"
	"log/slog"
	"strconv"
	"time"

	"github.com/neko/sdwan/backend/internal/idgen"
	"github.com/neko/sdwan/backend/internal/inventory"
	"github.com/neko/sdwan/backend/internal/linkqos"
	"github.com/neko/sdwan/backend/internal/monitoring"
	"github.com/neko/sdwan/backend/internal/notify"
	"github.com/neko/sdwan/backend/internal/probe"
	"github.com/neko/sdwan/backend/internal/store"
	"github.com/neko/sdwan/backend/internal/vmetrics"
)

// Loops runs periodic health polling, config snapshots, and link probing.
type Loops struct {
	Logger    *slog.Logger
	Inventory *inventory.Service
	Store     *store.PostgresStore
	VM        *vmetrics.Client
	Notifier  notify.FanOut
}

// PollAll refreshes enrolled device status and evaluates alerts.
func (l *Loops) PollAll(ctx context.Context) {
	devices, _, err := l.Store.Devices().List(ctx, "", store.Page{Number: 1, Size: 1000})
	if err != nil {
		l.Logger.Warn("poll: list devices failed", "err", err)
		return
	}
	var polled, online, fired, resolved int
	th := monitoring.DefaultThresholds()
	now := time.Now().UTC()
	for _, d := range devices {
		if !d.Enrolled {
			continue
		}
		dd, err := l.Inventory.Poll(ctx, "", d.ID)
		if err != nil {
			dd = d
		}
		polled++
		if dd.Status != nil && dd.Status.Online {
			online++
		}
		if l.VM.Enabled() {
			sample := vmetrics.DeviceSample{TenantID: dd.TenantID, DeviceID: dd.ID, Name: dd.Name}
			if dd.Status != nil {
				sample.Online = dd.Status.Online
				sample.CPU = float64(dd.Status.CPULoadPercent)
				sample.IfacesUp = dd.Status.InterfacesUp
				if dd.Status.TotalMemoryBytes > 0 {
					sample.MemRatio = float64(dd.Status.TotalMemoryBytes-dd.Status.FreeMemoryBytes) / float64(dd.Status.TotalMemoryBytes)
				}
			}
			_ = l.VM.WriteDevice(ctx, sample)
		}
		for _, c := range monitoring.Evaluate(dd, th) {
			if c.Active {
				a := store.Alert{
					ID: idgen.New("al"), TenantID: dd.TenantID, DeviceID: dd.ID,
					Code: c.Code, Severity: c.Severity, Title: c.Title, Detail: c.Detail,
				}
				if _, created, _ := l.Store.Alerts().Fire(ctx, a); created {
					fired++
					if l.Notifier.Enabled() {
						_ = l.Notifier.Send(ctx, notify.Message{Title: c.Title, Text: c.Detail, Severity: c.Severity})
					}
				}
			} else {
				if ok, _ := l.Store.Alerts().Resolve(ctx, dd.ID, c.Code, now); ok {
					resolved++
				}
			}
		}
	}
	if polled > 0 {
		l.Logger.Info("device poll cycle", "polled", polled, "online", online, "alerts_fired", fired, "alerts_resolved", resolved)
	}
}

// SnapshotAll captures config snapshots and fires drift alerts.
func (l *Loops) SnapshotAll(ctx context.Context) {
	devices, _, err := l.Store.Devices().List(ctx, "", store.Page{Number: 1, Size: 1000})
	if err != nil {
		return
	}
	var taken, drifted int
	now := time.Now().UTC()
	for _, d := range devices {
		if !d.Enrolled {
			continue
		}
		if _, _, err := l.Inventory.SnapshotConfig(ctx, "", d.ID, "scheduled"); err != nil {
			continue
		}
		taken++
		res, err := l.Inventory.Drift(ctx, "", d.ID)
		if err != nil {
			continue
		}
		if res.HasBaseline && res.Drifted {
			drifted++
			a := store.Alert{
				ID: idgen.New("al"), TenantID: d.TenantID, DeviceID: d.ID,
				Code: "config_drift", Severity: "warning",
				Title:  "配置漂移：" + d.Name,
				Detail: "检测到设备配置在平台外被修改（" + strconv.Itoa(len(res.Plan.Changes)) + " 处变更）",
			}
			_, _, _ = l.Store.Alerts().Fire(ctx, a)
		} else {
			_, _ = l.Store.Alerts().Resolve(ctx, d.ID, "config_drift", now)
		}
	}
	if taken > 0 {
		l.Logger.Info("config snapshot cycle", "taken", taken, "drifted", drifted)
	}
}

// ProbeLinks measures link quality from enrolled devices.
func (l *Loops) ProbeLinks(ctx context.Context) {
	links, err := l.Store.Links().ListAll(ctx)
	if err != nil {
		return
	}
	now := time.Now().UTC()
	var measured, down, fallback int
	for _, link := range links {
		m, err := l.Inventory.MeasureLink(ctx, "", link.DeviceID, link.Target, "", 5)
		if err != nil {
			res := probe.Run(ctx, probe.Spec{Kind: probe.KindICMP, Target: link.Target, Count: 5})
			score := linkqos.Score(linkqos.Metrics{LatencyMs: res.LatencyMs, JitterMs: res.JitterMs, Loss: res.Loss}, linkqos.DefaultScoreConfig())
			status := linkqos.Status(score, res.Loss)
			_ = l.Store.Links().UpdateMeasurement(ctx, link.ID, status, res.LatencyMs, res.JitterMs, res.Loss, score, now)
			fallback++
			if status == "down" {
				down++
			}
			continue
		}
		_ = l.Store.Links().UpdateMeasurement(ctx, link.ID, m.Status, m.Metrics.LatencyMs, m.Metrics.JitterMs, m.Metrics.Loss, m.Score, now)
		measured++
		if m.Status == "down" {
			down++
		}
	}
	// Refresh for alert evaluation.
	links, _ = l.Store.Links().ListAll(ctx)
	l.evaluateLinkAlerts(ctx, links)
	if len(links) > 0 {
		l.Logger.Info("link probe cycle", "links", len(links), "measured", measured, "fallback", fallback, "down", down)
	}
}
