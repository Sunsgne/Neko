package store

import (
	"context"
	"testing"

	"github.com/jackc/pgx/v5"
)

func TestWithRLSRequiresPool(t *testing.T) {
	ctx := context.Background()
	err := withRLS(ctx, nil, "ten_1", func(ctx context.Context, tx pgx.Tx) error {
		return nil
	})
	if err == nil {
		t.Fatal("expected error with nil pool")
	}
}
