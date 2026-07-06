// Package inventory implements device onboarding and the capability matrix.
package inventory

import (
	"context"
	"errors"
	"strings"
	"time"

	"github.com/neko/sdwan/backend/internal/routeros"
	"github.com/neko/sdwan/backend/internal/secret"
	"github.com/neko/sdwan/backend/internal/store"
)

// ErrInvalidInput indicates a validation failure.
var ErrInvalidInput = errors.New("invalid input")

// ErrTransitionNotAllowed indicates an illegal trust-state change.
var ErrTransitionNotAllowed = errors.New("trust transition not allowed")

// ErrNotEnrolled indicates the device has no stored credentials.
var ErrNotEnrolled = errors.New("device not enrolled (no stored credentials)")

// IDFunc generates unique identifiers.
type IDFunc func() string

// NowFunc returns the current time.
type NowFunc func() time.Time

// StatusProbe reads live device status over a management protocol.
type StatusProbe interface {
	Status(ctx context.Context, t routeros.Target) (store.DeviceStatus, error)
}

// Service contains device inventory business logic.
type Service struct {
	repo      store.DeviceRepository
	creds     store.CredentialRepository
	snaps     store.ConfigSnapshotRepository
	collector routeros.Collector
	probe     StatusProbe
	sealer    *secret.Sealer
	id        IDFunc
	now       NowFunc
}

// Deps are the dependencies for the inventory service.
type Deps struct {
	Devices     store.DeviceRepository
	Credentials store.CredentialRepository
	Snapshots   store.ConfigSnapshotRepository
	Collector   routeros.Collector
	Probe       StatusProbe
	Sealer      *secret.Sealer
	ID          IDFunc
	Now         NowFunc
}

// NewService builds an inventory service.
func NewService(d Deps) *Service {
	return &Service{
		repo:      d.Devices,
		creds:     d.Credentials,
		snaps:     d.Snapshots,
		collector: d.Collector,
		probe:     d.Probe,
		sealer:    d.Sealer,
		id:        d.ID,
		now:       d.Now,
	}
}

func validHostname(h string) bool {
	if h == "" || len(h) > 253 {
		return false
	}
	for _, label := range strings.Split(h, ".") {
		if label == "" {
			return false
		}
		for _, r := range label {
			if !(r >= 'a' && r <= 'z' || r >= 'A' && r <= 'Z' || r >= '0' && r <= '9' || r == '-') {
				return false
			}
		}
	}
	return true
}
