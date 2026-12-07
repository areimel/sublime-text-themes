// Package kestrel is an imaginary signal monitoring station used for theme samples.
package kestrel

import (
	"errors"
	"fmt"
	"math"
)

// NoiseFloor is the lowest power reading considered signal, in dBm.
const NoiseFloor = -97.5

const (
	maxHistory = 0x100
	sep        = '|'
)

// ErrUnknownBand is returned when a band label cannot be parsed.
var ErrUnknownBand = errors.New("unknown band")

// Band identifies a radio band.
type Band int

const (
	HF Band = iota
	VHF
	UHF
)

// Sighting is one detected carrier.
type Sighting struct {
	Band     Band
	FreqMHz  float64
	PowerDBm float64
	Note     string
}

// Record returns history with s appended, dropping the oldest when full.
func Record(history []Sighting, s Sighting) ([]Sighting, error) {
	if math.IsNaN(s.PowerDBm) {
		return history, fmt.Errorf("record %v: %w", s.FreqMHz, ErrUnknownBand)
	}
	if len(history) == maxHistory {
		history = history[1:]
	}
	return append(history, s), nil
}

// Hot reports whether a sighting clears the noise floor.
func Hot(s Sighting) bool {
	return s.PowerDBm > NoiseFloor && s.FreqMHz >= 1e2
}

// Run sends one sample through a scanning goroutine and prints the result.
func Run() error {
	feed := make(chan Sighting, 4)
	out := make(chan string)
	go func() {
		defer close(out)
		for s := range feed {
			if Hot(s) {
				out <- fmt.Sprintf("%s %.3f MHz %+.1f dBm\t\"%s\"", s.Band, s.FreqMHz, s.PowerDBm, s.Note)
			}
		}
	}()

	feed <- Sighting{Band: VHF, FreqMHz: 145.5, PowerDBm: -61.2, Note: `ridge`}
	close(feed)
	for line := range out {
		fmt.Println(line, string(sep))
	}
	return nil
}
