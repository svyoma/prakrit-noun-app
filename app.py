from flask import Flask, request, render_template, jsonify
from aksharamukha import transliterate
import re
import os

app = Flask(__name__)

# Helper functions

def detect_script(text):
    if any('\u0900' <= c <= '\u097F' for c in text):
        return 'Devanagari'
    return 'HK'

def transliterate_to_hk(text):
    return transliterate.process('Devanagari', 'HK', text) if detect_script(text) == 'Devanagari' else text

def transliterate_output(text, target):
    return transliterate.process('HK', target, text)

# Consonants the cluster check looks at, and those an h can aspirate.
_CLUSTER_CONSONANTS = 'kgcjTDNtdnpbmyrlvszh'
_ASPIRABLE = 'kgcjTDtdpb'


def _find_consonant_clusters(hk_text):
    """Runs of two or more consonants in Harvard-Kyoto text.

    An aspirate digraph counts as a single consonant, so 'ghara' has no
    cluster while 'dukkha' has one ('kkh') and 'gimha' has one ('mh').
    """
    clusters = []
    run = []
    i = 0
    while i < len(hk_text):
        char = hk_text[i]
        if char in _CLUSTER_CONSONANTS:
            if char in _ASPIRABLE and i + 1 < len(hk_text) and hk_text[i + 1] == 'h':
                run.append(hk_text[i:i + 2])
                i += 2
            else:
                run.append(char)
                i += 1
            continue
        if len(run) > 1:
            clusters.append(''.join(run))
        run = []
        i += 1
    if len(run) > 1:
        clusters.append(''.join(run))
    return clusters


def validate_prakrit_characters(text):
    # Convert to HK for consistent checking
    hk_text = transliterate_to_hk(text)
    
    # Single characters not found in Prakrit
    forbidden_singles = ['R', 'RR', 'lR', 'lRR', 'H', 'S']
    for char in forbidden_singles:
        if char in hk_text:
            return False, f"The character '{char}' is not found in Prakrit."
    
    # Check for any visarga (aH)
    if 'H' in hk_text:
        return False, f"The visarga (ः/H) is not found in Prakrit."
    
    # Define allowed conjuncts
    allowed_conjuncts = [
        'kk', 'kkh', 'gg', 'ggh', 'cc', 'cch', 'jj', 'jjh', 
        'TT', 'TTh', 'DD', 'DDh', 'NN', 'tt', 'tth', 'dd', 'ddh', 
        'nn', 'pp', 'pph', 'bb', 'bbh', 'mm', 'yy', 'rr', 'll', 
        'vv', 'ss', 'zz', 'dr', 'mh', 'nh', 'lh'
    ]
    
    # Special consonants that can form conjuncts with any consonant
    special_consonants = ['G', 'J', 'N', 'n', 'm']
    
    # All single consonants in HK scheme
    all_consonants = ['k', 'kh', 'g', 'gh', 'G', 'c', 'ch', 'j', 'jh', 'J', 
                      'T', 'Th', 'D', 'Dh', 'N', 't', 'th', 'd', 'dh', 'n', 
                      'p', 'ph', 'b', 'bh', 'm', 'y', 'r', 'l', 'v', 's', 'z', 'h']
    
    # Find all potential conjuncts in the text.
    #
    # Harvard-Kyoto writes the aspirates as digraphs: kh gh ch jh Th Dh th dh
    # ph bh. Scanning character by character therefore reads the h of an
    # aspirate as a second consonant, which used to reject every aspirated
    # stem - ghara, dhana, phala - as an illegal conjunct. So tokenise first,
    # counting an aspirate as one consonant, and treat a cluster as a run of
    # two or more consonant tokens.
    #
    # The run is joined back into a string, which is why the allowed_conjuncts
    # entries that contain an aspirate (kkh, ggh, cch, jjh, TTh, DDh, tth,
    # ddh, pph, bbh) still match: 'k' + 'kh' is 'kkh'. An h after m, n or l is
    # a consonant in its own right, not an aspirate marker, so mh, nh and lh
    # still come through as clusters.
    potential_conjuncts = _find_consonant_clusters(hk_text)
    
    for conjunct in potential_conjuncts:
        # Check if this is an allowed conjunct
        if conjunct in allowed_conjuncts:
            continue
            
        # Check if it starts with a special consonant
        valid = False
        for special in special_consonants:
            if conjunct.startswith(special):
                valid = True
                break
                
        # Check if it ends with a special consonant
        for special in special_consonants:
            if conjunct.endswith(special):
                valid = True
                break
                
        if not valid:
            return False, f"The conjunct '{conjunct}' is not allowed in Prakrit."
    
    return True, ""

def remove_last_vowel(word):
    for i in reversed(range(len(word))):
        if word[i] in 'aeiou':
            return word[:i] + word[i+1:]
    return word

def replace_vowel(word, replacement, ending, is_a):
    if is_a and ending == 'a':
        return word.rsplit('a', 1)[0] + replacement
    elif ending in 'iu':
        new_vowel = replacement if replacement else ('I' if ending == 'i' else 'U')
        return word.rsplit(ending, 1)[0] + new_vowel
    return word

def replace_last_vowel(word, to):
    chars = list(word)
    for i in range(len(chars) - 1, -1, -1):
        if chars[i] in "aiuAIU":
            chars[i] = to
            break
    return ''.join(chars)

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    word = request.form.get('word', '').strip()
    gender = request.form.get('gender', 'masculine')

    if not word:
        return jsonify({'error': 'Empty input'})
    
    # Validate if the word contains valid Prakrit characters
    is_valid, error_message = validate_prakrit_characters(word)
    if not is_valid:
        return jsonify({'error': error_message})
    
    word = transliterate_to_hk(word)
    ending = word[-1] if word else ''

    data = []
    skip_cases = set()

    if gender == 'neuter':
        no_vowel = remove_last_vowel(word)
        a_to_A = replace_vowel(word, 'A', ending, True)
        i_u_to_IU = replace_vowel(word, '', ending, False)

        def combine_plural(base):
            return [f"{base}iM", f"{base}i~", f"{base}Ni"]

        sg_M = f"{word}M"
        if ending == 'a':
            plural_base = a_to_A
        elif ending == 'i':
            plural_base = i_u_to_IU
        elif ending == 'u':
            plural_base = i_u_to_IU
        else:
            plural_base = word

        data.append({
            'case': 'First Case',
            'hk': {'sg': [sg_M], 'pl': combine_plural(plural_base)},
            'devanagari': {
                'sg': [transliterate_output(sg_M, 'Devanagari')],
                'pl': [transliterate_output(f, 'Devanagari') for f in combine_plural(plural_base)]
            }
        })

        data.append({
            'case': 'Second Case',
            'hk': {'sg': [sg_M], 'pl': combine_plural(plural_base)},
            'devanagari': {
                'sg': [transliterate_output(sg_M, 'Devanagari')],
                'pl': [transliterate_output(f, 'Devanagari') for f in combine_plural(plural_base)]
            }
        })

        gender = 'masculine'
        skip_cases = {'First Case', 'Second Case'}

    if gender == 'feminine':
        base_long, base_short, extra_a = '', '', False
        if ending == 'a':
            base_long = replace_last_vowel(word, 'A')
            base_short = replace_last_vowel(word, 'a')
        elif ending == 'A':
            base_long = word
            base_short = replace_last_vowel(word, 'a')
        elif ending == 'i':
            base_long = replace_last_vowel(word, 'I')
            base_short = replace_last_vowel(word, 'i')
        elif ending == 'I':
            base_long = word
            base_short = replace_last_vowel(word, 'i')
            extra_a = True
        elif ending == 'u':
            base_long = replace_last_vowel(word, 'U')
            base_short = replace_last_vowel(word, 'u')
        elif ending == 'U':
            base_long = word
            base_short = replace_last_vowel(word, 'u')
        else:
            base_long = base_short = word

        forms = [
            ("First Case",
             [base_long] if ending == 'A' else [base_long] + ([word + 'A'] if extra_a else []) if ending in 'iIuU' else [base_long, base_long + 'u', base_long + 'o'],
             [base_long, base_long + 'u', base_long + 'o'] if ending == 'A' else [base_long] + ([word + 'A'] if extra_a else []) + [base_long + 'u', base_long + 'o'] if ending in 'iIuU' else [base_long, base_long + 'u', base_long + 'o']),

            ("Second Case",
             [base_short + 'M'],
             [base_long, base_long + 'u', base_long + 'o'] if ending == 'A' else [base_long] + ([word + 'A'] if extra_a else []) + [base_long + 'u', base_long + 'o'] if ending in 'iIuU' else [base_long, base_long + 'u', base_long + 'o']),

            ("Third Case",
             [base_long + 'a', base_long + 'i', base_long + 'e'] if ending == 'A' else [base_long + 'a', base_long + 'A', base_long + 'i', base_long + 'e'],
             [base_long + 'hi', base_long + 'hiM', base_long + 'hi~']),

            ("Fourth Case",
             [base_long + 'a', base_long + 'i', base_long + 'e'] if ending == 'A' else [base_long + 'a', base_long + 'A', base_long + 'i', base_long + 'e'],
             [base_long + 'Na', base_long + 'NaM']),

            ("Fifth Case",
            [base_short + 'tto'] + [base_long + s for s in (['a', 'i', 'e', 'o', 'u', 'hinto'] if ending == 'A' else ['a', 'A', 'i', 'e', 'o', 'u', 'hinto'])],
            [base_short + 'tto', base_long + 'o', base_long + 'u', base_long + 'hinto', base_long + 'sunto']),

            ("Sixth Case",
             [base_long + 'a', base_long + 'i', base_long + 'e'] if ending == 'A' else [base_long + 'a', base_long + 'A', base_long + 'i', base_long + 'e'],
             [base_long + 'Na', base_long + 'NaM']),

            ("Seventh Case",
             [base_long + 'a', base_long + 'i', base_long + 'e'] if ending == 'A' else [base_long + 'a', base_long + 'A', base_long + 'i', base_long + 'e'],
             [base_long + 'su', base_long + 'suM']),
        ]

        for name, sg, pl in forms:
            data.append({
                'case': name,
                'hk': {'sg': sg, 'pl': pl},
                'devanagari': {
                    'sg': [transliterate_output(f, 'Devanagari') for f in sg],
                    'pl': [transliterate_output(f, 'Devanagari') for f in pl]
                }
            })
    else:
        no_vowel = remove_last_vowel(word)
        a_to_A = replace_vowel(word, 'A', ending, True)
        a_to_e = replace_vowel(word, 'e', ending, True)
        i_u_to_IU = replace_vowel(word, '', ending, False)

        def build_forms(suffixes):
            return [f"{b}{s}" for s, b in suffixes]

        cases = [
            ("First Case",
             [('o', no_vowel)] if ending == 'a' else [("", i_u_to_IU)] if ending in 'iu' else [],
             [("", a_to_A)] if ending == 'a' else [("a_u", no_vowel), ("ao", no_vowel), ("", i_u_to_IU), ("No", word)] if ending == 'i' else [("au", no_vowel), ("ao", no_vowel), ("", i_u_to_IU), ("No", word), ("avo", no_vowel)] if ending == 'u' else []),

            ("Second Case",
             [("M", word)],
             [("", a_to_A), ("", a_to_e)] if ending == 'a' else [(i_u_to_IU, ""), ("No", word)] if ending in 'iu' else []),

            ("Third Case",
             [("Na", a_to_e), ("NaM", a_to_e)] if ending == 'a' else [("NA", word)] if ending in 'iu' else [],
             [("hi", a_to_e), ("hiM", a_to_e), ("hi~", a_to_e)] if ending == 'a' else [("hi", i_u_to_IU), ("hiM", i_u_to_IU), ("hi~", i_u_to_IU)] if ending in 'iu' else []),

            ("Fourth Case",
             [("ssa", word)] if ending == 'a' else [("ssa", word), ("No", word)] if ending in 'iu' else [],
             [("Na", a_to_A), ("NaM", a_to_A)] if ending == 'a' else [("Na", i_u_to_IU), ("NaM", i_u_to_IU)] if ending in 'iu' else []),

            ("Fifth Case",
             [("tto", word), ("o", a_to_A), ("u", a_to_A), ("hi", a_to_A), ("hinto", a_to_A)] if ending == 'a' else [("tto", word), ("o", i_u_to_IU), ("u", i_u_to_IU), ("hinto", i_u_to_IU), ("No", word)] if ending in 'iu' else [],
             [("tto", word), ("o", a_to_A), ("u", a_to_A), ("hi", a_to_A), ("hi", a_to_e), ("hinto", a_to_A), ("hinto", a_to_e), ("sunto", a_to_A), ("sunto", a_to_e)] if ending == 'a' else [("tto", word), ("o", i_u_to_IU), ("u", i_u_to_IU), ("hinto", i_u_to_IU), ("sunto", i_u_to_IU)] if ending in 'iu' else []),

            ("Sixth Case",
             [("ssa", word)] if ending == 'a' else [("ssa", word), ("No", word)] if ending in 'iu' else [],
             [("Na", a_to_A), ("NaM", a_to_A)] if ending == 'a' else [("Na", i_u_to_IU), ("NaM", i_u_to_IU)] if ending in 'iu' else []),

            ("Seventh Case",
             [("e", no_vowel), ("mmi", word)] if ending == 'a' else [("mmi", word)] if ending in 'iu' else [],
             [("su", a_to_e), ("suM", a_to_e)] if ending == 'a' else [("su", i_u_to_IU), ("suM", i_u_to_IU)] if ending in 'iu' else []),
        ]

        for name, singular_suffixes, plural_suffixes in cases:
            if name in skip_cases:
                continue
            hk_sg = build_forms(singular_suffixes)
            hk_pl = build_forms(plural_suffixes)
            data.append({
                'case': name,
                'hk': {'sg': hk_sg, 'pl': hk_pl},
                'devanagari': {
                    'sg': [transliterate_output(f, 'Devanagari') for f in hk_sg],
                    'pl': [transliterate_output(f, 'Devanagari') for f in hk_pl]
                }
            })

    return jsonify(data)

if __name__ == '__main__':
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
