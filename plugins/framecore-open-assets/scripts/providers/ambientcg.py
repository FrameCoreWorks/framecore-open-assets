from core import asset, variant, endpoint, core_terms, CC0


def search(client, query, category, limit):
    # The API wants every word to match, so "old paper texture" finds nothing while "paper" finds six materials.
    terms = core_terms(query)
    tries = [' '.join(terms)] + ([terms[-1]] if len(terms) > 1 else [])
    for words in tries:
        data = client.json(endpoint('https://ambientcg.com/api/v3/assets', q=words, type='material', limit=limit,
                                   include='downloads'), 'Search ambientCG v3 materials and packages for: ' + words)
        if data.get('assets'):
            break
    return [asset('ambientcg', obj['id'], obj['id'], 'ambientCG', 'https://ambientcg.com/a/' + obj['id'],
                  [variant(v['url'], v.get('attributes', ''), bytes=v.get('size', 0))
                   for v in sorted(obj.get('downloads', []), key=lambda x: x.get('size', 0))
                   if v.get('extension') == 'zip'], CC0, category,
                  ['Material texture package; not a finished illustration or stock photo.'])
            for obj in data.get('assets', [])[:limit]]
