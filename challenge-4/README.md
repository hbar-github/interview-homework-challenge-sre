# Challenge 4: What's wrong?

## Reproduce

The binary is compiled for x86_64 Linux (per the challenge tip). On an x86_64 host it runs natively;
on anything else, run it inside `--platform linux/amd64` ubuntu container:

```bash
docker run --rm -it --platform linux/amd64 -v $PWD:/workspace -w /workspace ubuntu:latest bash
```

```bash
./blackbox
```
Output: `Ooooh, what's wrong? :(` (exit code 255)

## Diagnose

```bash
strings -a blackbox | grep -iE "magic|congrat|wrong|\.txt"
```
Output:
```
the_magic_filez.txt
Congrats! :)
Ooooh, what's wrong? :(
```

```bash
objdump -d blackbox | grep -B2 -A15 "<main>:"
```
Output:
```
    1164:	e9 77 ff ff ff       	jmp    10e0 <register_tm_clones>

0000000000001169 <main>:
    1169:	f3 0f 1e fa          	endbr64 
    116d:	55                   	push   %rbp
    116e:	48 89 e5             	mov    %rsp,%rbp
    1171:	be 00 00 00 00       	mov    $0x0,%esi
    1176:	48 8d 3d 87 0e 00 00 	lea    0xe87(%rip),%rdi        # 2004 <_IO_stdin_used+0x4>
    117d:	e8 ee fe ff ff       	call   1070 <access@plt>
    1182:	85 c0                	test   %eax,%eax
    1184:	75 18                	jne    119e <main+0x35>
    1186:	48 8d 3d 8b 0e 00 00 	lea    0xe8b(%rip),%rdi        # 2018 <_IO_stdin_used+0x18>
    118d:	b8 00 00 00 00       	mov    $0x0,%eax
    1192:	e8 c9 fe ff ff       	call   1060 <printf@plt>
    1197:	b8 00 00 00 00       	mov    $0x0,%eax
    119c:	eb 16                	jmp    11b4 <main+0x4b>
    119e:	48 8d 3d 80 0e 00 00 	lea    0xe80(%rip),%rdi        # 2025 <_IO_stdin_used+0x25>
    11a5:	b8 00 00 00 00       	mov    $0x0,%eax
    11aa:	e8 b1 fe ff ff       	call   1060 <printf@plt>
    11af:	b8 ff ff ff ff       	mov    $0xffffffff,%eax
```

The three strings sit next to each other in `.rodata`, and the disassembly around `main` shows a
libc file-check call (`access@plt` at 0x117d) gating which message string gets loaded. At address 0x1182-0x1184, 
the return value of `access()` is tested, and a conditional jump determines the flow: if the file exists 
(access returns 0), execution falls through to load "Congrats! :)" (at 0x1186); if it does not exist 
(access returns non-zero), a jump to 0x119e loads "Ooooh, what's wrong? :(" instead. That's an
`if (file_exists("the_magic_filez.txt")) print("Congrats! :)"); else print("Ooooh, ...")` pattern
compiled straight through — no obfuscation, no hidden flag parsing, just a missing file.

## Fix

```bash
touch the_magic_filez.txt
./blackbox
```
Output: `Congrats! :)` (exit code 0)

`the_magic_filez.txt` (0 bytes) is committed alongside `blackbox` in this directory, so running the
binary from a checkout of this repo works immediately with no extra setup.
