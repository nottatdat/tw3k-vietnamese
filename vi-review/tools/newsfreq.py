"""Count, in 1M Vietnamese news sentences (Leipzig vie_news_2022_1M), every lowercase 1-4 syllable n-gram that
occurs in our translations. Output newsfreq.json {ngram: count}.  usage: python3 -I tools/newsfreq.py"""
import json, re, unicodedata, collections, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYL = re.compile(r"[^\W\d_]+", re.U)
def grams(t):
    s = [x.lower() for x in SYL.findall(unicodedata.normalize('NFC', t))]
    for n in (1, 2, 3, 4):
        for i in range(len(s) - n + 1): yield ' '.join(s[i:i + n])
want = set()
for r in json.load(open(f'{W}/corpus.json')): want.update(grams(r['vi']))
print('ngrams in our corpus', len(want))
c = collections.Counter()
for line in open(f'{W}/news_sentences.txt', encoding='utf8'):
    t = line.split('\t', 1)[-1]
    c.update(g for g in grams(t) if g in want)
json.dump(dict(c), open(f'{W}/newsfreq.json', 'w'), ensure_ascii=False)
print('counted', len(c))
