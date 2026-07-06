// Package bootstrap wires shared dependencies for API and worker entrypoints.
package bootstrap

import (
	"context"
	"log/slog"
	"os"
	"time"

	"github.com/neko/sdwan/backend/internal/audit"
	"github.com/neko/sdwan/backend/internal/auth"
	"github.com/neko/sdwan/backend/internal/catalog"
	"github.com/neko/sdwan/backend/internal/config"
	"github.com/neko/sdwan/backend/internal/idgen"
	"github.com/neko/sdwan/backend/internal/inventory"
	"github.com/neko/sdwan/backend/internal/observability"
	"github.com/neko/sdwan/backend/internal/routeros"
	"github.com/neko/sdwan/backend/internal/secret"
	"github.com/neko/sdwan/backend/internal/seed"
	"github.com/neko/sdwan/backend/internal/session"
	"github.com/neko/sdwan/backend/internal/store"
	"github.com/neko/sdwan/backend/internal/tenant"
	"github.com/neko/sdwan/backend/internal/users"
	"github.com/neko/sdwan/backend/internal/vmetrics"
)

// Runtime holds wired dependencies shared by API and worker processes.
type Runtime struct {
	Config    config.Config
	Logger    *slog.Logger
	Store     store.Store
	Postgres  *store.PostgresStore
	Audit     audit.Recorder
	Catalog   *catalog.Catalog
	Tenants   *tenant.Service
	Inventory *inventory.Service
	Users     users.Repository
	Sessions  *session.Store
	Auth      auth.Authenticator
	Sealer    *secret.Sealer
	VM        *vmetrics.Client
	Now       func() time.Time
}

// Options tune bootstrap behaviour.
type Options struct {
	SeedDemo bool
}

// LoadLogger builds the structured logger from config.
func LoadLogger(cfg config.Config) *slog.Logger {
	return observability.NewLogger(cfg.LogLevel, cfg.Env)
}

// OpenStore connects the configured store backend and runs migrations when
// using Postgres.
func OpenStore(ctx context.Context, cfg config.Config, logger *slog.Logger) (store.Store, *store.PostgresStore, audit.Recorder, error) {
	var st store.Store
	var pg *store.PostgresStore
	var auditRec audit.Recorder = audit.NewMemoryRecorder()

	switch cfg.Store {
	case "postgres":
		var err error
		pg, err = store.OpenPostgres(ctx, cfg.DatabaseURL)
		if err != nil {
			return nil, nil, nil, err
		}
		if err := pg.Migrate(ctx); err != nil {
			pg.Close()
			return nil, nil, nil, err
		}
		st = pg
		auditRec = pg.AuditRecorder()
		logger.Info("using postgres store (migrations applied)")
	case "memory", "":
		st = store.NewMemory()
		logger.Info("using memory store")
	default:
		logger.Warn("unknown store, falling back to memory", "store", cfg.Store)
		st = store.NewMemory()
	}
	return st, pg, auditRec, nil
}

// Wire assembles the full runtime from an opened store.
func Wire(ctx context.Context, cfg config.Config, logger *slog.Logger, st store.Store, pg *store.PostgresStore, auditRec audit.Recorder, opts Options) (*Runtime, error) {
	now := func() time.Time { return time.Now().UTC() }

	sealer, err := secret.New(cfg.SecretKey)
	if err != nil {
		return nil, err
	}

	cat := catalog.New()
	if opts.SeedDemo || cfg.Seed {
		if err := seed.Demo(ctx, st, cat); err != nil {
			logger.Error("seed failed", "err", err)
		} else {
			logger.Info("demo data seeded")
		}
	}

	tenantSvc := tenant.NewService(st, func() string { return idgen.New("ten") }, now)
	inv := NewInventory(st, sealer, func() string { return idgen.New("dev") }, now)

	var authn auth.Authenticator
	var userRepo users.Repository
	var sessions *session.Store
	if cfg.AuthEnabled || cfg.Seed || opts.SeedDemo {
		if pg != nil {
			userRepo = users.NewPostgresRepository(pg.Pool())
		} else {
			userRepo = users.NewMemoryRepository()
		}
		sessions = session.NewStore(st.Sessions(), 12*time.Hour)
		seed.Users(ctx, userRepo, cfg.AdminEmail, cfg.AdminPassword)
		authn = sessions
		logger.Info("authentication enabled", "admin", firstNonEmpty(cfg.AdminEmail, "admin@neko.io"), "users_backend", map[bool]string{true: "postgres", false: "memory"}[pg != nil])
	}

	return &Runtime{
		Config:    cfg,
		Logger:    logger,
		Store:     st,
		Postgres:  pg,
		Audit:     auditRec,
		Catalog:   cat,
		Tenants:   tenantSvc,
		Inventory: inv,
		Users:     userRepo,
		Sessions:  sessions,
		Auth:      authn,
		Sealer:    sealer,
		VM:        vmetrics.New(cfg.VMURL),
		Now:       now,
	}, nil
}

// NewInventory builds the inventory service with RouterOS integration.
func NewInventory(st store.Store, sealer *secret.Sealer, id inventory.IDFunc, now inventory.NowFunc) *inventory.Service {
	return inventory.NewService(inventory.Deps{
		Devices:     st.Devices(),
		Credentials: st.Credentials(),
		Snapshots:   st.Snapshots(),
		Collector:   routeros.NewRestCollector(),
		Probe:       routeros.ClientProbe{},
		Sealer:      sealer,
		ID:          id,
		Now:         now,
	})
}

// Version returns the service version from NEKO_VERSION or a default.
func Version() string {
	return firstNonEmpty(os.Getenv("NEKO_VERSION"), "0.1.0")
}

func firstNonEmpty(vals ...string) string {
	for _, v := range vals {
		if v != "" {
			return v
		}
	}
	return ""
}
