; AoC 2026, part 1: dusty shed -- 6502 version of part1.bas
;
; Reads the part numbers from the SEQ file "input" on drive 8, counts them,
; and prints the product of the three most common part numbers.
;
; Build (see ./run): cl65 -t c64 -C c64-asm.cfg -u __EXEHDR__ -o part1.prg part1.asm
; The -u __EXEHDR__ pulls in cc65's "10 SYS 2061" BASIC stub, so LOAD + RUN works.

; KERNAL entry points
SETLFS  = $FFBA
SETNAM  = $FFBD
OPEN    = $FFC0
CLOSE   = $FFC3
CHKIN   = $FFC6
CLRCHN  = $FFCC
CHRIN   = $FFCF
CHROUT  = $FFD2
READST  = $FFB7

CR      = $0D
CRSR_UP = $91

LFN     = 2                     ; open 2,8,2,"input,s,r"
DEVICE  = 8
SECADDR = 2

MAXNUM  = 1000                  ; part numbers 0..999, like dim c%(999)

ptr     = $FB                   ; zero page pointers free for user programs
strp    = $FD

.macro  print   str
        lda     #<str
        ldy     #>str
        jsr     puts
.endmacro

.macro  newline
        lda     #CR
        jsr     CHROUT
.endmacro

; ---------------------------------------------------------------------------

.code

main:
        ; clear the count table (BSS is not part of the .prg)
        lda     #<counts
        sta     ptr
        lda     #>counts
        sta     ptr+1
        lda     #0
        tay
        ldx     #>COUNTS_SIZE
@clear: sta     (ptr),y
        iny
        bne     @clear
        inc     ptr+1
        dex
        bne     @clear

        print   s_opening
        lda     #LFN
        ldx     #DEVICE
        ldy     #SECADDR
        jsr     SETLFS
        lda     #FNAME_LEN
        ldx     #<fname
        ldy     #>fname
        jsr     SETNAM
        jsr     OPEN
        bcc     :+
        jmp     open_error
:       ldx     #LFN
        jsr     CHKIN
        bcc     :+
        jmp     open_error
:
        print   s_opened

        lda     #0
        sta     lines
        sta     lines+1

; --- read loop: one number per line ---------------------------------------

read_number:
        lda     #0
        sta     num
        sta     num+1
        sta     have_digit

read_char:
        jsr     CHRIN
        sta     char
        jsr     READST
        sta     status
        and     #%10111111      ; anything besides EOF is an error
        beq     :+
        jmp     read_error
:

        lda     char
        cmp     #'0'
        bcc     end_number
        cmp     #'9'+1
        bcs     end_number

        and     #$0F            ; num = num * 10 + digit
        sta     digit
        asl     num             ; num * 2
        rol     num+1
        lda     num
        ldx     num+1
        asl     num             ; num * 4
        rol     num+1
        asl     num             ; num * 8
        rol     num+1
        clc                     ; num * 8 + num * 2
        adc     num
        sta     num
        txa
        adc     num+1
        sta     num+1
        clc
        lda     num
        adc     digit
        sta     num
        bcc     :+
        inc     num+1
:       lda     #1
        sta     have_digit

        lda     status
        beq     read_char       ; last byte may be a digit (no final CR)

end_number:
        lda     have_digit
        beq     :+              ; empty line
        jsr     count_number
        jsr     show_progress
:       lda     status
        beq     read_number

; --- done reading ----------------------------------------------------------

        jsr     CLRCHN
        newline
        print   s_closing
        lda     #LFN
        jsr     CLOSE
        newline
        print   s_finding
        jmp     find_top3

open_error:
        print   s_open_error
        jmp     close_and_exit

read_error:
        jsr     CLRCHN
        newline
        print   s_read_error
close_and_exit:
        jsr     CLRCHN
        lda     #LFN
        jsr     CLOSE
        rts

; --- c%(num) = c%(num) + 1, ignoring numbers out of range ------------------

count_number:
        inc     lines
        bne     :+
        inc     lines+1
:       lda     num+1
        cmp     #>MAXNUM
        bcc     @ok
        bne     @skip
        lda     num
        cmp     #<MAXNUM
        bcs     @skip
@ok:    lda     num
        ldx     num+1
        jsr     set_ptr
        ldy     #0
        clc
        lda     (ptr),y
        adc     #1
        sta     (ptr),y
        iny
        lda     (ptr),y
        adc     #0
        sta     (ptr),y
@skip:  rts

; --- "line N value V", then back up so the next one overwrites it ----------

show_progress:
        print   s_line
        lda     lines
        ldx     lines+1
        jsr     print_u16
        print   s_value
        lda     num
        ldx     num+1
        jsr     print_u16
        print   s_progress_end
        rts

; --- three passes: find the largest count, multiply, clear it --------------

find_top3:
        lda     #1
        sta     prod
        sta     k
        lda     #0
        sta     prod+1
        sta     prod+2
        sta     prod+3

@pass:  lda     #0
        sta     maxc
        sta     maxc+1
        sta     best
        sta     best+1
        sta     idx
        sta     idx+1
        lda     #<counts
        sta     ptr
        lda     #>counts
        sta     ptr+1

@scan:  ldy     #1              ; if c%(i) > m then m = c%(i): b = i
        lda     (ptr),y
        cmp     maxc+1
        bcc     @next
        bne     @greater
        dey
        lda     (ptr),y
        cmp     maxc
        bcc     @next
        beq     @next
@greater:
        ldy     #0
        lda     (ptr),y
        sta     maxc
        iny
        lda     (ptr),y
        sta     maxc+1
        lda     idx
        sta     best
        lda     idx+1
        sta     best+1
@next:  clc
        lda     ptr
        adc     #2
        sta     ptr
        bcc     :+
        inc     ptr+1
:       inc     idx
        bne     :+
        inc     idx+1
:       lda     idx
        cmp     #<MAXNUM
        bne     @scan
        lda     idx+1
        cmp     #>MAXNUM
        bne     @scan

        lda     best            ; c%(b) = 0
        ldx     best+1
        jsr     set_ptr
        lda     #0
        tay
        sta     (ptr),y
        iny
        sta     (ptr),y

        lda     #'['            ; print "[k] b"
        jsr     CHROUT
        lda     k
        ldx     #0
        jsr     print_u16
        print   s_bracket
        lda     best
        ldx     best+1
        jsr     print_u16
        newline

        jsr     mul_prod_best   ; p = p * b

        inc     k
        lda     k
        cmp     #4
        beq     :+
        jmp     @pass
:

        print   s_multiplied
        ldx     #3
:       lda     prod,x
        sta     val,x
        dex
        bpl     :-
        jsr     print_u32
        newline
        rts

; --- helpers ---------------------------------------------------------------

; ptr = counts + 2 * (X:A)
set_ptr:
        asl
        sta     ptr
        txa
        rol
        tax
        clc
        lda     ptr
        adc     #<counts
        sta     ptr
        txa
        adc     #>counts
        sta     ptr+1
        rts

; prod = prod * best (32 x 16 bits, truncated to 32 bits); destroys best
mul_prod_best:
        lda     #0
        sta     res
        sta     res+1
        sta     res+2
        sta     res+3
        ldx     #16
@bit:   asl     res
        rol     res+1
        rol     res+2
        rol     res+3
        asl     best
        rol     best+1
        bcc     @skip
        clc
        lda     res
        adc     prod
        sta     res
        lda     res+1
        adc     prod+1
        sta     res+1
        lda     res+2
        adc     prod+2
        sta     res+2
        lda     res+3
        adc     prod+3
        sta     res+3
@skip:  dex
        bne     @bit
        ldx     #3
:       lda     res,x
        sta     prod,x
        dex
        bpl     :-
        rts

; print zero-terminated string at Y:A
puts:   sta     strp
        sty     strp+1
        ldy     #0
:       lda     (strp),y
        beq     :+
        jsr     CHROUT
        iny
        bne     :-
:       rts

; print X:A as unsigned decimal
print_u16:
        sta     val
        stx     val+1
        lda     #0
        sta     val+2
        sta     val+3
        ; fall through

; print val (32 bits, destroyed) as unsigned decimal, no leading zeros.
; Binary to BCD: shift val left bit by bit and double the BCD number with
; decimal-mode ADC, adding the shifted-out bit as carry.
print_u32:
        lda     #0
        ldx     #4
:       sta     bcd,x
        dex
        bpl     :-
        ldx     #32
        php
        sei                     ; the KERNAL IRQ handler doesn't CLD
        sed
@bit:   asl     val
        rol     val+1
        rol     val+2
        rol     val+3
        lda     bcd
        adc     bcd
        sta     bcd
        lda     bcd+1
        adc     bcd+1
        sta     bcd+1
        lda     bcd+2
        adc     bcd+2
        sta     bcd+2
        lda     bcd+3
        adc     bcd+3
        sta     bcd+3
        lda     bcd+4
        adc     bcd+4
        sta     bcd+4
        dex
        bne     @bit
        plp                     ; back to binary mode, IRQs as before

        ldy     #0              ; Y = 1 once a digit has been printed
        ldx     #4
@byte:  lda     bcd,x
        lsr
        lsr
        lsr
        lsr
        jsr     @digit
        cpx     #0              ; always print the last digit
        bne     :+
        ldy     #1
:       lda     bcd,x
        and     #$0F
        jsr     @digit
        dex
        bpl     @byte
        rts

@digit: cmp     #0
        bne     :+
        cpy     #0
        beq     @done           ; leading zero
:       ldy     #1
        ora     #'0'
        jsr     CHROUT
@done:  rts

; ---------------------------------------------------------------------------

.rodata

fname:          .byte   "input,s,r"
FNAME_LEN       = * - fname

s_opening:      .byte   "opening input ...", CR, 0
s_opened:       .byte   "input opened, reading numbers", CR, 0
s_closing:      .byte   "closing input ...", CR, 0
s_finding:      .byte   "finding three largest numbers ...", CR, 0
s_line:         .byte   "line ", 0
s_value:        .byte   " value ", 0
s_progress_end: .byte   "  ", CR, CRSR_UP, 0
s_bracket:      .byte   "] ", 0
s_multiplied:   .byte   "multiplied: ", 0
s_open_error:   .byte   "cannot open input", CR, 0
s_read_error:   .byte   "read error", CR, 0

; ---------------------------------------------------------------------------

.bss

COUNTS_SIZE     = $0800         ; 1000 16-bit counts, rounded up to whole pages
counts:         .res    COUNTS_SIZE

num:            .res    2
digit:          .res    1
have_digit:     .res    1
char:           .res    1
status:         .res    1
lines:          .res    2
k:              .res    1
idx:            .res    2
maxc:           .res    2
best:           .res    2
prod:           .res    4
res:            .res    4
val:            .res    4
bcd:            .res    5
