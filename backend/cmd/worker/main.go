// Command worker runs background jobs: device health polling, config snapshots,
// and link quality probing.
package main

import (
	"context"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/neko/sdwan/backend/internal/bootstrap"
	"github.com/neko/sdwan/backend/internal/config"
	"github.com/neko/sdwan/backend/internal/notify"
	"github.com/neko/sdwan/backend/internal/worker"
)

func main() {
	cfg := config.Load()
	logger := bootstrap.LoadLogger(cfg)
	logger.Info("worker started", "env", cfg.Env, "store", cfg.Store)

	if cfg.Store != "postgres" {
		logger.Warn("worker requires postgres store to share device state; idling", "store", cfg.Store)
		idle()
		return
	}

	ctx := context.Background()
	st, pg, auditRec, err := bootstrap.OpenStore(ctx, cfg, logger)
	if err != nil {
		logger.Error("postgres unavailable", "err", err)
		os.Exit(1)
	}
	defer pg.Close()

	rt, err := bootstrap.Wire(ctx, cfg, logger, st, pg, auditRec, bootstrap.Options{})
	if err != nil {
		logger.Error("bootstrap failed", "err", err)
		os.Exit(1)
	}

	notifier := notify.FromEnv(cfg.AlertWebhook, cfg.DingTalkURL, cfg.WeComURL)
	logger.Info("alert notifications", "channels", len(notifier.Notifiers))

	loops := &worker.Loops{
		Logger:    logger,
		Inventory: rt.Inventory,
		Store:     pg,
		VM:        rt.VM,
		Notifier:  notifier,
	}

	snmpLoop := worker.NewSNMPLoopFromEnv(logger, rt.Inventory, pg)
	if snmpLoop != nil {
		logger.Info("snmp polling enabled", "community", "configured")
		go snmpLoop.RunPeriodic(context.Background(), 2*time.Minute)
	}

	pollInterval := 30 * time.Second
	snapInterval := 5 * time.Minute
	linkInterval := 60 * time.Second
	logger.Info("loops running",
		"poll", pollInterval.String(),
		"snapshot", snapInterval.String(),
		"links", linkInterval.String(),
		"vm", rt.VM.Enabled(),
	)

	pollTicker := time.NewTicker(pollInterval)
	defer pollTicker.Stop()
	snapTicker := time.NewTicker(snapInterval)
	defer snapTicker.Stop()
	linkTicker := time.NewTicker(linkInterval)
	defer linkTicker.Stop()

	jobCtx := context.Background()
	loops.PollAll(jobCtx)
	loops.SnapshotAll(jobCtx)
	loops.ProbeLinks(jobCtx)

	stop := make(chan os.Signal, 1)
	signal.Notify(stop, os.Interrupt, syscall.SIGTERM)
	for {
		select {
		case <-pollTicker.C:
			loops.PollAll(jobCtx)
		case <-snapTicker.C:
			loops.SnapshotAll(jobCtx)
		case <-linkTicker.C:
			loops.ProbeLinks(jobCtx)
		case <-stop:
			logger.Info("worker stopped")
			return
		}
	}
}

func idle() {
	stop := make(chan os.Signal, 1)
	signal.Notify(stop, os.Interrupt, syscall.SIGTERM)
	<-stop
}
