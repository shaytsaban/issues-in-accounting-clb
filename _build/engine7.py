"""The live-sheet engine of lecture 7 on: xl.js that also knows MEDIAN (peer multiples).
xl.js itself is left alone, so the taught decks keep rebuilding byte-identical."""
PAIRS = (("case 'MIN':return nums.length", "case 'MEDIAN':{if(!nums.length)return ERR('#NUM!');const q=[...nums].sort((x,y)=>x-y),h=q.length>>1;return q.length%2?q[h]:(q[h-1]+q[h])/2;}\n    case 'MIN':return nums.length"),
         ("'IRR','MAX','MIN'", "'IRR','MAX','MEDIAN','MIN'"))


def median(js):
    for a, b in PAIRS:
        assert js.count(a) == 1, (a, js.count(a))
        js = js.replace(a, b)
    return js
