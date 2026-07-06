package inventory

import (
	"context"
	"encoding/json"
	"fmt"
	"strings"

	"github.com/neko/sdwan/backend/internal/routeros"
	"github.com/neko/sdwan/backend/internal/store"
)

type storedCreds struct {
	Username string `json:"u"`
	Password string `json:"p"`
}

// TargetForDevice resolves enrolled credentials for a device.
func (s *Service) TargetForDevice(ctx context.Context, d *store.Device) (routeros.Target, error) {
	return s.targetForDevice(ctx, d)
}

func (s *Service) targetForDevice(ctx context.Context, d *store.Device) (routeros.Target, error) {
	if s.creds == nil || s.sealer == nil {
		return routeros.Target{}, fmt.Errorf("%w: credentials not configured", ErrInvalidInput)
	}
	cred, err := s.creds.Get(ctx, d.ID)
	if err != nil {
		return routeros.Target{}, ErrNotEnrolled
	}
	plain, err := s.sealer.Open(cred.Sealed)
	if err != nil {
		return routeros.Target{}, err
	}
	var sc storedCreds
	if err := json.Unmarshal(plain, &sc); err != nil {
		return routeros.Target{}, err
	}
	return routeros.Target{Address: d.MgmtAddress, Username: sc.Username, Secret: sc.Password}, nil
}

func (s *Service) configClient(ctx context.Context, tenantID, id, user, pass string) (*routeros.Client, *store.Device, error) {
	d, err := s.repo.Get(ctx, tenantID, id)
	if err != nil {
		return nil, nil, err
	}
	var target routeros.Target
	if strings.TrimSpace(user) != "" {
		target = routeros.Target{Address: d.MgmtAddress, Username: user, Secret: pass}
	} else {
		target, err = s.targetForDevice(ctx, d)
		if err != nil {
			return nil, nil, err
		}
	}
	return routeros.NewClient(target), d, nil
}
