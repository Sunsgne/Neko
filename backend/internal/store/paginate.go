package store

func paginate[T any](items []T, page Page) ([]T, int, error) {
	page = page.Normalize()
	total := len(items)
	start := page.Offset()
	if start >= total {
		return []T{}, total, nil
	}
	end := start + page.Size
	if end > total {
		end = total
	}
	return items[start:end], total, nil
}
