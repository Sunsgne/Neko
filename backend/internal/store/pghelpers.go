package store

import (
	"encoding/json"
	"errors"

	"github.com/jackc/pgx/v5"
)

func mapPgError(err error) error {
	if err == nil {
		return nil
	}
	if errors.Is(err, pgx.ErrNoRows) {
		return ErrNotFound
	}
	var pgErr interface{ SQLState() string }
	if errors.As(err, &pgErr) && pgErr.SQLState() == "23505" {
		return ErrConflict
	}
	return err
}

func nullable(s string) any {
	if s == "" {
		return nil
	}
	return s
}

func marshalCaps(c *CapabilityMatrix) ([]byte, error) {
	if c == nil {
		return nil, nil
	}
	return json.Marshal(c)
}

func marshalStatus(s *DeviceStatus) ([]byte, error) {
	if s == nil {
		return nil, nil
	}
	return json.Marshal(s)
}

type rowScanner interface {
	Scan(dest ...any) error
}

func scanDevice(row rowScanner) (*Device, error) {
	var d Device
	var platform, trust, role string
	var tenantID *string
	var caps, status []byte
	if err := row.Scan(&d.ID, &tenantID, &d.Name, &d.MgmtAddress, &role, &d.Region, &platform, &d.Model,
		&d.Serial, &trust, &caps, &status, &d.Enrolled, &d.LastSeenAt, &d.CreatedAt, &d.UpdatedAt); err != nil {
		return nil, mapPgError(err)
	}
	if tenantID != nil {
		d.TenantID = *tenantID
	}
	d.Role = DeviceRole(role)
	d.Platform = DevicePlatform(platform)
	d.TrustState = TrustState(trust)
	if len(caps) > 0 {
		var cm CapabilityMatrix
		if err := json.Unmarshal(caps, &cm); err == nil {
			d.Capabilities = &cm
		}
	}
	if len(status) > 0 {
		var st DeviceStatus
		if err := json.Unmarshal(status, &st); err == nil {
			d.Status = &st
		}
	}
	return &d, nil
}
