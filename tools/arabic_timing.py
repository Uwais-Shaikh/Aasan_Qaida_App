"""Arabic text decomposition and Roman Urdu spelling step generation for audio timing.
Follows the requirements in ANTIGRAVITY_PROMPT.md.
"""
import re
import unicodedata

LETTER_NAMES = {
    'ا': 'alif', 'أ': 'alif', 'إ': 'alif', 'آ': 'alif madd', 'ٱ': 'alif',
    'ب': 'be', 'ت': 'te', 'ة': 'te', 'ث': 'se', 'ج': 'jeem', 'ح': 'haa',
    'خ': 'khaa', 'د': 'daal', 'ذ': 'zaal', 'ر': 're', 'ز': 'ze',
    'س': 'seen', 'ش': 'sheen', 'ص': 'suaad', 'ض': 'zuaad', 'ط': 'toe',
    'ظ': 'zoe', 'ع': 'ain', 'غ': 'ghain', 'ف': 'fe', 'ق': 'qaaf',
    'ك': 'kaaf', 'ک': 'kaaf', 'ل': 'laam', 'م': 'meem', 'ن': 'noon',
    'و': 'waao', 'ؤ': 'waao hamza', 'ه': 'haa', 'ہ': 'haa', 'ھ': 'haa',
    'ء': 'hamza', 'ئ': 'hamza', 'ي': 'ye', 'ى': 'ye', 'ے': 'ye'
}

LETTER_SOUNDS = {
    'ا': 'a', 'أ': 'a', 'إ': 'i', 'ء': 'a',
    'ب': 'b', 'ت': 't', 'ة': 't', 'ث': 's', 'ج': 'j', 'ح': 'h', 'خ': 'kh',
    'د': 'd', 'ذ': 'z', 'ر': 'r', 'ز': 'z', 'س': 's', 'ش': 'sh', 'ص': 's',
    'ض': 'z', 'ط': 't', 'ظ': 'z', 'ع': 'a', 'غ': 'gh', 'ف': 'f', 'ق': 'q',
    'ك': 'k', 'ک': 'k', 'ل': 'l', 'م': 'm', 'ن': 'n', 'و': 'w', 'ه': 'h',
    'ہ': 'h', 'ھ': 'h', 'ي': 'y', 'ى': 'a', 'ے': 'e'
}

def is_combining(ch):
    cat = unicodedata.category(ch)
    return cat.startswith('M') or ch in '\u0651\u0652\u064e\u064f\u0650\u064b\u064c\u064d\u0670\u0656\u0657\u0653\u06e1'

def split_clusters(text):
    clusters = []
    current = ''
    for ch in text:
        if ch in (' ', '\u200C', '\u200D'):
            if current:
                clusters.append(current)
                current = ''
            continue
        if is_combining(ch):
            current += ch if current else ch
        else:
            if current:
                clusters.append(current)
            current = ch
    if current:
        clusters.append(current)
    return clusters

def describe_cluster(cluster):
    base = ''
    marks = []
    for ch in cluster:
        if not is_combining(ch) and not base:
            base = ch
        else:
            marks.append(ch)

    letter_name = LETTER_NAMES.get(base, base)
    letter_sound = LETTER_SOUNDS.get(base, '')
    harakat_names = []
    vowel = ''

    for m in marks:
        if m == '\u064E':
            harakat_names.append('zabar')
            vowel = 'a'
        elif m == '\u0650':
            harakat_names.append('zer')
            vowel = 'i'
        elif m == '\u064F':
            harakat_names.append('pesh')
            vowel = 'u'
        elif m == '\u064B':
            harakat_names.append('do zabar')
            vowel = 'an'
        elif m == '\u064D':
            harakat_names.append('do zer')
            vowel = 'in'
        elif m == '\u064C':
            harakat_names.append('do pesh')
            vowel = 'un'
        elif m == '\u0670':
            harakat_names.append('khada zabar')
            vowel = 'aa'
        elif m == '\u0656':
            harakat_names.append('khadi zer')
            vowel = 'ee'
        elif m == '\u0657':
            harakat_names.append('ulta pesh')
            vowel = 'oo'
        elif m == '\u0651':
            harakat_names.append('tashdeed')
        elif m in ('\u0652', '\u06E1'):
            harakat_names.append('jazm')

    if not harakat_names:
        return letter_name

    res = letter_name + ' ' + ' '.join(harakat_names)
    if vowel and letter_sound:
        res += ' ' + (vowel if base in ('ا', 'ء') else letter_sound + vowel)
    return res

def romanize_word(text):
    clusters = split_clusters(text)
    out = ''
    for c in clusters:
        base = c[0]
        s = '' if base in ('ا', 'أ', 'ء') else LETTER_SOUNDS.get(base, '')
        has_kz = '\u0670' in c
        has_kzer = '\u0656' in c
        has_up = '\u0657' in c
        has_dz = '\u064B' in c
        has_dzer = '\u064D' in c
        has_dp = '\u064C' in c
        has_z = '\u064E' in c
        has_zer = '\u0650' in c
        has_p = '\u064F' in c

        out += s
        if has_kz: out += 'aa'
        elif has_kzer: out += 'ee'
        elif has_up: out += 'oo'
        elif has_dz: out += 'an'
        elif has_dzer: out += 'in'
        elif has_dp: out += 'un'
        elif has_z: out += 'a'
        elif has_zer: out += 'i'
        elif has_p: out += 'u'
    return out or text
