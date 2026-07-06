package users

import (
	"context"
	"os"
	"testing"

	"github.com/jackc/pgx/v5/pgxpool"
)

func TestPostgresRepository(t *testing.T) {
	dsn := getenv("DATABASE_URL", "")
	if dsn == "" {
		t.Skip("DATABASE_URL not set")
	}
	ctx := context.Background()
	pool, err := pgxpool.New(ctx, dsn)
	if err != nil {
		t.Fatal(err)
	}
	defer pool.Close()

	repo := NewPostgresRepository(pool)
	u := User{ID: "usr_test", Email: "test-refactor@neko.io", DisplayName: "Test", TenantID: "ten_acme"}
	if err := repo.Add(ctx, u, "secret123"); err != nil {
		t.Fatal(err)
	}
	got, err := repo.Verify(ctx, u.Email, "secret123")
	if err != nil || got.ID != u.ID {
		t.Fatalf("verify failed: %v", err)
	}
}

func getenv(k, fb string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return fb
}
