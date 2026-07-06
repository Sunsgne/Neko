package users

import (
	"strings"
)

// EncodePassword returns a stored password representation (salt:hash).
func EncodePassword(password string) string {
	salt, hash := hashPassword(password)
	return salt + ":" + hash
}

// MatchPassword checks a plaintext password against an encoded stored value.
func MatchPassword(password, encoded string) bool {
	parts := strings.SplitN(encoded, ":", 2)
	if len(parts) != 2 {
		return false
	}
	return verifyPassword(password, parts[0], parts[1])
}
