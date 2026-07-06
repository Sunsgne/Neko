package worker

import (
	"context"
	"fmt"
	"time"

	"github.com/neko/sdwan/backend/internal/idgen"
	"github.com/neko/sdwan/backend/internal/linkqos"
	"github.com/neko/sdwan/backend/internal/probe"
	"github.com/neko/sdwan/backend/internal/store"
)

// evaluateLinkAlerts fires/resolves link quality alerts based on measured score.
func (l *Loops) evaluateLinkAlerts(ctx context.Context, links []*store.Link) {
	now := time.Now().UTC()
	for _, link := range links {
		code := "link_degraded"
		if link.Score >= 70 && link.Loss < 0.05 {
			_, _ = l.Store.Alerts().Resolve(ctx, link.DeviceID, code, now)
			continue
		}
		a := store.Alert{
			ID: idgen.New("al"), TenantID: link.TenantID, DeviceID: link.DeviceID,
			Code: code, Severity: "warning",
			Title:  "链路质量下降：" + link.Name,
			Detail: fmt.Sprintf("评分 %.0f，丢包 %.0f%%", link.Score, link.Loss*100),
		}
		_, _, _ = l.Store.Alerts().Fire(ctx, a)
	}
}
