package users

import (
	"context"
	"strings"

	"github.com/jackc/pgx/v5/pgxpool"
)

// PostgresRepository persists users in PostgreSQL (migration 0001 users table).
type PostgresRepository struct {
	pool *pgxpool.Pool
}

// NewPostgresRepository builds a Postgres-backed user repository.
func NewPostgresRepository(pool *pgxpool.Pool) *PostgresRepository {
	return &PostgresRepository{pool: pool}
}

// Add registers or updates a user account.
func (r *PostgresRepository) Add(ctx context.Context, u User, password string) error {
	email := strings.ToLower(strings.TrimSpace(u.Email))
	_, err := r.pool.Exec(ctx,
		`INSERT INTO users (id, tenant_id, email, display_name, password_hash, is_operator, status, created_at, updated_at)
		 VALUES ($1,$2,$3,$4,$5,$6,'active',now(),now())
		 ON CONFLICT (tenant_id, email) DO UPDATE SET
		   display_name=EXCLUDED.display_name,
		   password_hash=EXCLUDED.password_hash,
		   is_operator=EXCLUDED.is_operator,
		   updated_at=now()`,
		u.ID, nullableTenant(u.TenantID), email, u.DisplayName, EncodePassword(password), u.IsOperator)
	return err
}

// ByEmail returns a user by email (first match across tenants for login).
func (r *PostgresRepository) ByEmail(ctx context.Context, email string) (User, error) {
	email = strings.ToLower(strings.TrimSpace(email))
	var u User
	var tenantID *string
	err := r.pool.QueryRow(ctx,
		`SELECT id, tenant_id, email, display_name, password_hash, is_operator
		 FROM users WHERE lower(email)=$1 ORDER BY is_operator DESC LIMIT 1`, email).
		Scan(&u.ID, &tenantID, &u.Email, &u.DisplayName, &u.hash, &u.IsOperator)
	if err != nil {
		return User{}, ErrNotFound
	}
	if tenantID != nil {
		u.TenantID = *tenantID
	}
	return u, nil
}

// SetPassword updates a user's password.
func (r *PostgresRepository) SetPassword(ctx context.Context, email, password string) error {
	email = strings.ToLower(strings.TrimSpace(email))
	ct, err := r.pool.Exec(ctx,
		`UPDATE users SET password_hash=$2, updated_at=now() WHERE lower(email)=$1`, email, EncodePassword(password))
	if err != nil {
		return err
	}
	if ct.RowsAffected() == 0 {
		return ErrNotFound
	}
	return nil
}

// Verify checks credentials and returns the user on success.
func (r *PostgresRepository) Verify(ctx context.Context, email, password string) (User, error) {
	u, err := r.ByEmail(ctx, email)
	if err != nil {
		return User{}, err
	}
	if !MatchPassword(password, u.hash) {
		return User{}, ErrNotFound
	}
	return u, nil
}

func nullableTenant(id string) any {
	if id == "" {
		return nil
	}
	return id
}
