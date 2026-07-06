package inventory

import (
	"context"
	"encoding/json"
	"fmt"

	"github.com/neko/sdwan/backend/internal/configengine"
	"github.com/neko/sdwan/backend/internal/routeros"
	"github.com/neko/sdwan/backend/internal/store"
)

func (s *Service) SnapshotConfig(ctx context.Context, tenantID, id, source string) (*store.ConfigSnapshot, configengine.State, error) {
	if s.snaps == nil {
		return nil, configengine.State{}, fmt.Errorf("%w: snapshots not configured", ErrInvalidInput)
	}
	d, err := s.repo.Get(ctx, tenantID, id)
	if err != nil {
		return nil, configengine.State{}, err
	}
	target, err := s.targetForDevice(ctx, d)
	if err != nil {
		return nil, configengine.State{}, err
	}
	state, err := routeros.NewApplier(target, nil).Snapshot(ctx)
	if err != nil {
		return nil, configengine.State{}, err
	}
	raw, _ := json.Marshal(state)
	snap := store.ConfigSnapshot{
		ID: s.id(), TenantID: d.TenantID, DeviceID: d.ID, Source: source,
		State: raw, StatementCount: len(state.Statements), TakenAt: s.now(),
	}
	if err := s.snaps.Save(ctx, snap); err != nil {
		return nil, configengine.State{}, err
	}
	return &snap, state, nil
}

func (s *Service) ListSnapshots(ctx context.Context, tenantID, id string, limit int) ([]*store.ConfigSnapshot, error) {
	if _, err := s.repo.Get(ctx, tenantID, id); err != nil {
		return nil, err
	}
	return s.snaps.List(ctx, id, limit)
}

func (s *Service) GetSnapshot(ctx context.Context, tenantID, deviceID, snapshotID string) (*store.ConfigSnapshot, configengine.State, error) {
	if s.snaps == nil {
		return nil, configengine.State{}, fmt.Errorf("%w: snapshots not configured", ErrInvalidInput)
	}
	if _, err := s.repo.Get(ctx, tenantID, deviceID); err != nil {
		return nil, configengine.State{}, err
	}
	snap, err := s.snaps.Get(ctx, snapshotID)
	if err != nil {
		return nil, configengine.State{}, err
	}
	if snap.DeviceID != deviceID {
		return nil, configengine.State{}, store.ErrNotFound
	}
	var state configengine.State
	_ = json.Unmarshal(snap.State, &state)
	return snap, state, nil
}

func (s *Service) ApplyDesiredConfig(ctx context.Context, tenantID, deviceID string, desired configengine.State, opts configengine.ApplyOptions) (configengine.ApplyResult, configengine.Plan, error) {
	d, err := s.repo.Get(ctx, tenantID, deviceID)
	if err != nil {
		return configengine.ApplyResult{}, configengine.Plan{}, err
	}
	target, err := s.targetForDevice(ctx, d)
	if err != nil {
		return configengine.ApplyResult{}, configengine.Plan{}, err
	}
	return configengine.Execute(ctx, routeros.NewApplier(target, nil), nil, desired, opts)
}

func (s *Service) RestoreSnapshot(ctx context.Context, tenantID, deviceID, snapshotID string) (configengine.ApplyResult, configengine.Plan, error) {
	_, state, err := s.GetSnapshot(ctx, tenantID, deviceID, snapshotID)
	if err != nil {
		return configengine.ApplyResult{}, configengine.Plan{}, err
	}
	return s.ApplyDesiredConfig(ctx, tenantID, deviceID, state, configengine.ApplyOptions{})
}

// DriftResult describes config drift between the two most recent snapshots.
type DriftResult struct {
	HasBaseline bool              `json:"has_baseline"`
	Drifted     bool              `json:"drifted"`
	Plan        configengine.Plan `json:"plan"`
}

func (s *Service) Drift(ctx context.Context, tenantID, id string) (DriftResult, error) {
	if _, err := s.repo.Get(ctx, tenantID, id); err != nil {
		return DriftResult{}, err
	}
	snaps, err := s.snaps.List(ctx, id, 2)
	if err != nil {
		return DriftResult{}, err
	}
	if len(snaps) < 2 {
		return DriftResult{HasBaseline: false}, nil
	}
	var prev, cur configengine.State
	_ = json.Unmarshal(snaps[1].State, &prev)
	_ = json.Unmarshal(snaps[0].State, &cur)
	plan := configengine.ComputeDiff(prev, cur, configengine.RiskOptions{})
	return DriftResult{HasBaseline: true, Drifted: !plan.Empty(), Plan: plan}, nil
}
