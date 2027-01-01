//go:build !linux

package main

import "errors"

var errLinuxOnly = errors.New("confinement needs Linux namespaces")

func supervise(string, []string) (int, error) { return 0, errLinuxOnly }

func confine(string, []string) (int, error) { return 0, errLinuxOnly }
