package inventory

import (
	"context"

	"github.com/neko/sdwan/backend/internal/linkqos"
)

// LinkMeasurement is the result of probing a link from the device.
type LinkMeasurement struct {
	Metrics linkqos.Metrics `json:"metrics"`
	Score   float64         `json:"score"`
	Status  string          `json:"status"`
}

func (s *Service) RESTList(ctx context.Context, tenantID, id, path, user, pass string) ([]map[string]any, error) {
	c, _, err := s.configClient(ctx, tenantID, id, user, pass)
	if err != nil {
		return nil, err
	}
	return c.List(ctx, path)
}

func (s *Service) RESTCreate(ctx context.Context, tenantID, id, path string, attrs map[string]string, user, pass string) error {
	c, _, err := s.configClient(ctx, tenantID, id, user, pass)
	if err != nil {
		return err
	}
	return c.Create(ctx, path, attrs)
}

func (s *Service) MeasureLink(ctx context.Context, tenantID, deviceID, target, iface string, count int) (LinkMeasurement, error) {
	c, _, err := s.configClient(ctx, tenantID, deviceID, "", "")
	if err != nil {
		return LinkMeasurement{}, err
	}
	rtts, sent, err := c.Ping(ctx, target, count, iface)
	if err != nil {
		return LinkMeasurement{}, err
	}
	m := linkqos.Aggregate(rtts, sent)
	score := linkqos.Score(m, linkqos.DefaultScoreConfig())
	return LinkMeasurement{Metrics: m, Score: score, Status: linkqos.Status(score, m.Loss)}, nil
}

func (s *Service) RESTSet(ctx context.Context, tenantID, id, path string, attrs map[string]string, user, pass string) error {
	c, _, err := s.configClient(ctx, tenantID, id, user, pass)
	if err != nil {
		return err
	}
	return c.Set(ctx, path, attrs)
}

func (s *Service) RESTUpdate(ctx context.Context, tenantID, id, path, itemID string, attrs map[string]string, user, pass string) error {
	c, _, err := s.configClient(ctx, tenantID, id, user, pass)
	if err != nil {
		return err
	}
	return c.Update(ctx, path, itemID, attrs)
}

func (s *Service) RESTDelete(ctx context.Context, tenantID, id, path, itemID, user, pass string) error {
	c, _, err := s.configClient(ctx, tenantID, id, user, pass)
	if err != nil {
		return err
	}
	return c.Delete(ctx, path, itemID)
}
