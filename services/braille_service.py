from constants.braille_map import CHO, JUNG, JONG, DOUBLE, SPACE

CHO_LIST = [
    'ㄱ','ㄲ','ㄴ','ㄷ','ㄸ','ㄹ','ㅁ','ㅂ','ㅃ',
    'ㅅ','ㅆ','ㅇ','ㅈ','ㅉ','ㅊ','ㅋ','ㅌ','ㅍ','ㅎ'
]

JUNG_LIST = [
    'ㅏ','ㅐ','ㅑ','ㅒ','ㅓ','ㅔ','ㅕ','ㅖ',
    'ㅗ','ㅘ','ㅙ','ㅚ','ㅛ',
    'ㅜ','ㅝ','ㅞ','ㅟ','ㅠ',
    'ㅡ','ㅢ','ㅣ'
]

JONG_LIST = [
    '', 'ㄱ','ㄲ','ㄳ','ㄴ','ㄵ','ㄶ','ㄷ','ㄹ',
    'ㄺ','ㄻ','ㄼ','ㄽ','ㄾ','ㄿ','ㅀ',
    'ㅁ','ㅂ','ㅄ','ㅅ','ㅆ','ㅇ','ㅈ',
    'ㅊ','ㅋ','ㅌ','ㅍ','ㅎ'
]

DOUBLE_CHO = {'ㄲ':'ㄱ','ㄸ':'ㄷ','ㅃ':'ㅂ','ㅆ':'ㅅ','ㅉ':'ㅈ'}
DOUBLE_JONG = {
    'ㄳ':['ㄱ','ㅅ'], 'ㄵ':['ㄴ','ㅈ'], 'ㄶ':['ㄴ','ㅎ'],
    'ㄺ':['ㄹ','ㄱ'], 'ㄻ':['ㄹ','ㅁ'], 'ㄼ':['ㄹ','ㅂ'],
    'ㄽ':['ㄹ','ㅅ'], 'ㄾ':['ㄹ','ㅌ'], 'ㄿ':['ㄹ','ㅍ'],
    'ㅀ':['ㄹ','ㅎ'], 'ㅄ':['ㅂ','ㅅ']
}

def text_to_braille(text: str) -> list:
    result = []

    for ch in text:
        if ch == " ":
            result.append(SPACE)
            continue

        if '가' <= ch <= '힣':
            code = ord(ch) - 0xAC00
            cho = CHO_LIST[code // 588]
            jung = JUNG_LIST[(code % 588) // 28]
            jong = JONG_LIST[code % 28]

            # 초성
            if cho in DOUBLE_CHO:
                result.append(DOUBLE)
                result.append(CHO[DOUBLE_CHO[cho]])
            else:
                result.append(CHO.get(cho, SPACE))

            # 중성
            result.append(JUNG.get(jung, SPACE))

            # 종성
            if jong:
                if jong in DOUBLE_JONG:
                    for j in DOUBLE_JONG[jong]:
                        result.append(JONG.get(j, SPACE))
                else:
                    result.append(JONG.get(jong, SPACE))

    return result
