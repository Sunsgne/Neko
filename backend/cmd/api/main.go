// Command api runs the Neko control-plane HTTP API.
package main

import (
	"context"
	"errors"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/neko/sdwan/backend/internal/bootstrap"
	"github.com/neko/sdwan/backend/internal/config"
	"github.com/neko/sdwan/backend/internal/httpapi"
	"github.com/neko/sdwan/backend/internal/idgen"
	"github.com/neko/sdwan/backend/internal/metrics"
)

func main() {
	cfg := config.Load()
	logger := bootstrap.LoadLogger(cfg)

	ctx := context.Background()
	st, pg, auditRec, err := bootstrap.OpenStore(ctx, cfg, logger)
	if err != nil {
		logger.Error("store unavailable", "err", err)
		os.Exit(1)
	}
	if pg != nil {
		defer pg.Close()
	}

	rt, err := bootstrap.Wire(ctx, cfg, logger, st, pg, auditRec, bootstrap.Options{})
	if err != nil {
		logger.Error("bootstrap failed", "err", err)
		os.Exit(1)
	}

	srv := httpapi.New(httpapi.Deps{
		Logger:    rt.Logger,
		Tenants:   rt.Tenants,
		Inventory: rt.Inventory,
		Catalog:   rt.Catalog,
		Users:     rt.Users,
		Sessions:  rt.Sessions,
		Audit:     rt.Audit,
		Alerts:    rt.Store.Alerts(),
		Dns:       rt.Store.Dns(),
		QoS:       rt.Store.QoS(),
		Links:     rt.Store.Links(),
		VM:        rt.VM,
		IDGen:     idgen.New,
		Metrics:   metrics.NewRegistry(),
		StoreKind: cfg.Store,
		Version:   bootstrap.Version(),
		Auth:      rt.Auth,
	})

	httpServer := &http.Server{
		Addr:              cfg.HTTPAddr,
		Handler:           srv.Handler(),
		ReadHeaderTimeout: 10 * time.Second,
	}

	go func() {
		logger.Info("api listening", "addr", cfg.HTTPAddr, "env", cfg.Env, "store", cfg.Store)
		if err := httpServer.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			logger.Error("server error", "err", err)
			os.Exit(1)
		}
	}()

	stop := make(chan os.Signal, 1)
	signal.Notify(stop, os.Interrupt, syscall.SIGTERM)
	<-stop
	logger.Info("shutting down")

	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := httpServer.Shutdown(shutdownCtx); err != nil {
		logger.Error("graceful shutdown failed", "err", err)
		os.Exit(1)
	}
	logger.Info("bye")
}
