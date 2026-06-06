from django import template


register = template.Library()

CENSORED = (
    'редиска'
)

@register.filter()
def censor(text):
    words = text.split()
    censored_words = []

    for word in words:
        clean_word = word.strip('.,:?!')
        clean_word_lower = clean_word.lower()

        if clean_word_lower in CENSORED:
            censored = clean_word[0] + '*' * (len(clean_word) - 2) + clean_word[-1]
            censored += word[len(clean_word):]
            censored_words.append(censored)
        else:
            censored_words.append(word)

    return ' '.join(censored_words)