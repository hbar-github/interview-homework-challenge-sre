# Challenge 1: Basic search

`sample.log` (3660 lines) uses the format:
`[date] user - HTTP/version status "METHOD /path"`

Fields by position: `$2`=user, `$5`=status, `$6`=`"METHOD`, `$7`=`path"`.

## 1. Count all lines with 500 HTTP code

```bash
grep -c " 500 " sample.log
```
Padding the code with spaces avoids false positives like `1500` or `/500-page`.
Result: 714

## 2. GET requests from `yoko` to `/rrhh` that returned 200

```bash
awk '$2 == "yoko" && $5 == "200" && $6 == "\"GET" && $7 == "/rrhh\""' sample.log | wc -l
```
`awk` reads the file once and evaluates all four conditions in the same pass, cheaper than chaining
three `grep` processes through two pipes for a file this shape.
Result: 4

## 3. Requests to `/`

```bash
grep -c '"[A-Z]* /"' sample.log
```
`[A-Z]*` matches any all-caps HTTP method (GET, POST, HEAD, DELETE, ...) immediately followed by ` /"`,
i.e. root path exactly, not `/rrhh` or similar.
Result: 717

## 4. Lines without a 5XX code

```bash
grep -vc " 5[0-9][0-9] " sample.log
```
`-v` inverts the match; `5[0-9][0-9]` matches any 3-digit code starting with 5.
Result: 2191

## 5. Replace 503 -> 500, then count 500

```bash
sed 's/ 503 / 500 /g' sample.log | grep -c " 500 "
```
`sed` streams the substitution to stdout (the source file is left untouched); the following `grep`
counts every line now reading 500, which includes both the original 500s and the ones just relabelled
from 503.
Result: 1469

