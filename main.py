import json
import pdb

INVALID = "\n\s\t./,();`\'\"<>（） 。，。%0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ[]"


def get_jyutping(string):
    result = ""
    with open("char_to_jyutping.json", 'r') as f:
        data = json.load(f)

        was_invalid = False

        for char in string:
            if char in INVALID:
                result += char
                was_invalid = True
            else:
                if was_invalid:
                    was_invalid = False
                    result += " "
                result += data[char] + " "
        return result


def deconstruct(char):
    if char in INVALID:
        return " "
    with open("yuezhu.json", 'r') as f:
        char_buffer = char
        last_index = 0
        tone_value = 0
        data = json.load(f)

        if char[:-1] == "ng":
            consonant_tones = data['consonant_tones']
            consonant_with_tone = consonant_tones["ng"][int(char[-1])]
            return consonant_with_tone
        if char[:-1] == "m":
            consonant_tones = data['consonant_tones']
            consonant_with_tone = consonant_tones["m"][int(char[-1])]
            return consonant_with_tone

        # INITIALS
        consonant_buffer = ""
        consonants = data['consonant_mapping']
        initial_value_jyutping = ""
        initial_value_yuezhu = ""

        for i in range(len(char_buffer)):
            consonant_buffer += char_buffer[i]
            if consonant_buffer in consonants:
                initial_value_jyutping = consonant_buffer
                last_index = i

        if initial_value_jyutping == '':
            initial_value_yuezhu = None
        else:
            initial_value_yuezhu = consonants[initial_value_jyutping]
            char_buffer = char_buffer[last_index + 1:]

        last_index = 0

        # print(char, initial_value_yuezhu, char_buffer)

        # VOWELS
        vowels = data['vowel_mapping']
        vowel_buffer = ""
        vowel_value_jyutping = ""
        vowel_value_yuezhu = ""

        for i in range(len(char_buffer)):
            vowel_buffer += char_buffer[i]
            if vowel_buffer in vowels:
                vowel_value_jyutping = vowel_buffer
                last_index = i

        if vowel_value_jyutping == "":
            vowel_value_yuezhu = None
        else:
            vowel_value_yuezhu = vowels[vowel_value_jyutping]

        char_buffer = char_buffer[last_index + 1:]

        # FINAL CONSONANT
        final_consonants = data['consonant_finals']
        final_consonant_buffer = ""
        final_consonant_value_jyutping = ""
        final_consonant_value_yuezhu = ""

        last_index = 0

        for i in range(len(char_buffer)):
            final_consonant_buffer += char_buffer[i]
            if final_consonant_buffer in final_consonants:
                final_consonant_value_jyutping = final_consonant_buffer
                last_index = i

        # CONSTRUCT FINAL

        combined_final = ""

        if final_consonant_value_jyutping == "":
            combined_final = vowel_value_yuezhu
        else:
            final_consonant_value_yuezhu = consonants[final_consonant_value_jyutping]
            char_buffer = char_buffer[last_index + 1:]

            # CONSTRUCT FINAL

            combined_final = f"{vowel_value_yuezhu} {final_consonant_value_yuezhu}"

        # Convert tone value
        tone_lookup = data['jyut_to_yuezh']
        tone_value = tone_lookup[int(char_buffer[len(char_buffer) - 1]) - 1] - 1

        finals = data['finals']

        final_block = ("", "")

        if combined_final in finals:
            if ' ' not in combined_final:
                final_block = (combined_final, None)
            else:
                splitted = combined_final.split(' ')
                final_block = (splitted[0], splitted[1])

        # GET VOWEL WITH TONE
        vowel_tones = data['vowel_tones']
        # print(final_block, char, vowel_value_yuezhu, initial_value_yuezhu, final_consonant_value_yuezhu)

        vowel_with_tone = vowel_tones[final_block[0]][tone_value]

        # FINAL

        completed_string = ""

        start = ""
        middle = ""
        end = ""

        start = initial_value_yuezhu
        middle = vowel_with_tone
        end = final_block[1]

        if final_block[1] is None:
            end = ""
        if initial_value_yuezhu is None:
            start = ""

    completed_string = start + middle + end

    return completed_string


def parse(string):
    final = ""
    with open("char_to_jyutping.json", 'r') as f:
        data = json.load(f)
        was_invalid = False
        for i in range(len(string)):
            if string[i] in INVALID:
                final += string[i]
                was_invalid = True
                continue
            if was_invalid:
                was_invalid = False
                final += " "
            final += deconstruct(data[string[i]]) + " "
    return final

def demo():
    test = """各位觀眾，大家好，歡迎收睇今晚嘅新聞報道，我係[主播名]。"""
    print(f"ZH (汉子 {parse('汉子')} {get_jyutping('汉子')}):\n", test)
    print(f"Jyutping (粤拼 {parse('粤拼')} {get_jyutping('粤拼')}):\n", get_jyutping(test))
    print()
    print(f"ZH (汉子 {parse('汉子')} {get_jyutping('汉子')}):\n", test)
    print(f"yuezhu (粤注 {parse('粤注')} {get_jyutping('粤注')}):\n", parse(test))

    numbers = "一二三四五六七八九十"
    print()
    print(numbers)
    print(get_jyutping(numbers))
    print(parse(numbers))


def main():
    # parse("你好")
    pass


if __name__ == '__main__':
    main()
