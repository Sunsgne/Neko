package routeros

import (
	"crypto/tls"
	"net/http"
	"time"
)

const defaultRESTTimeout = 15 * time.Second

// RESTTransportOptions configure the shared RouterOS REST HTTP client.
type RESTTransportOptions struct {
	Insecure bool
	Timeout  time.Duration
}

// NewRESTHTTPClient returns an HTTP client suitable for RouterOS REST calls.
// Self-signed certificates are skipped by default because RouterOS devices
// commonly use them.
func NewRESTHTTPClient(opts RESTTransportOptions) *http.Client {
	timeout := opts.Timeout
	if timeout <= 0 {
		timeout = defaultRESTTimeout
	}
	return &http.Client{
		Timeout: timeout,
		Transport: &http.Transport{
			TLSClientConfig: &tls.Config{InsecureSkipVerify: opts.Insecure}, //nolint:gosec
		},
	}
}
