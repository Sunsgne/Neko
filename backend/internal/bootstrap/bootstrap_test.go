package bootstrap

import (
	"context"
	"testing"
	"time"

	"github.com/neko/sdwan/backend/internal/config"
	"github.com/neko/sdwan/backend/internal/secret"
)

func TestWireMemoryStore(t *testing.T) {
	cfg := config.Load()
	cfg.Store = "memory"
	cfg.Seed = false
	cfg.AuthEnabled = false
	logger := LoadLogger(cfg)

	st, pg, auditRec, err := OpenStore(context.Background(), cfg, logger)
	if err != nil {
		t.Fatalf("OpenStore: %v", err)
	}
	if pg != nil {
		t.Fatal("expected nil postgres for memory store")
	}
	if auditRec == nil {
		t.Fatal("expected audit recorder")
	}

	rt, err := Wire(context.Background(), cfg, logger, st, pg, auditRec, Options{})
	if err != nil {
		t.Fatalf("Wire: %v", err)
	}
	if rt.Inventory == nil || rt.Tenants == nil || rt.Sealer == nil {
		t.Fatal("expected wired services")
	}
}

func TestNewInventory(t *testing.T) {
	cfg := config.Load()
	logger := LoadLogger(cfg)
	st, _, _, err := OpenStore(context.Background(), cfg, logger)
	if err != nil {
		t.Fatal(err)
	}
	sealer, err := secret.New(cfg.SecretKey)
	if err != nil {
		t.Fatal(err)
	}
	inv := NewInventory(st, sealer, func() string { return "dev_test" }, func() time.Time { return time.Unix(0, 0).UTC() })
	if inv == nil {
		t.Fatal("expected inventory service")
	}
}
