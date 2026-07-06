package worker

import (
	"context"
	"log/slog"
	"os"
	"time"

	"github.com/neko/sdwan/backend/internal/inventory"
	"github.com/neko/sdwan/backend/internal/snmp"
	"github.com/neko/sdwan/backend/internal/store"
)

// SNMPLoop polls enrolled devices via SNMP when NEKO_SNMP_COMMUNITY is set.
type SNMPLoop struct {
	Logger    *slog.Logger
	Inventory *inventory.Service
	Store     *store.PostgresStore
	Community string
	Engine    *snmp.Engine
}

// PollOnce reads basic SNMP health from enrolled devices.
func (s *SNMPLoop) PollOnce(ctx context.Context) {
	if s.Community == "" {
		return
	}
	devices, _, err := s.Store.Devices().List(ctx, "", store.Page{Number: 1, Size: 500})
	if err != nil {
		return
	}
	engine := s.Engine
	if engine == nil {
		engine = snmp.NewEngine()
	}
	var polled int
	for _, d := range devices {
		if !d.Enrolled || d.MgmtAddress == "" {
			continue
		}
		cred := snmp.Credential{Version: snmp.V2c, Community: s.Community}
		_, err := engine.Get(d.MgmtAddress, cred, snmp.OIDsysDescr)
		if err != nil {
			continue
		}
		polled++
	}
	if polled > 0 {
		s.Logger.Info("snmp poll cycle", "polled", polled)
	}
}

// NewSNMPLoopFromEnv builds an SNMP loop when configured.
func NewSNMPLoopFromEnv(logger *slog.Logger, inv *inventory.Service, st *store.PostgresStore) *SNMPLoop {
	community := os.Getenv("NEKO_SNMP_COMMUNITY")
	if community == "" {
		return nil
	}
	return &SNMPLoop{
		Logger:    logger,
		Inventory: inv,
		Store:     st,
		Community: community,
		Engine:    snmp.NewEngine(),
	}
}

// RunPeriodic starts SNMP polling on interval until ctx cancelled.
func (s *SNMPLoop) RunPeriodic(ctx context.Context, interval time.Duration) {
	if s == nil {
		return
	}
	ticker := time.NewTicker(interval)
	defer ticker.Stop()
	s.PollOnce(ctx)
	for {
		select {
		case <-ctx.Done():
			return
		case <-ticker.C:
			s.PollOnce(ctx)
		}
	}
}
