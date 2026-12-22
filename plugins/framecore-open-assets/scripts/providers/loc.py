"""LoC: two photograph collections whose authors gave them to the public domain (Gottlieb, Highsmith).

Both are searched in one adapter so that they share one request pace: the Library allows about ten requests a
minute for one client, whatever the collection.
"""
import re

from core import asset, variant, endpoint, https, query_terms, match_score

COLLECTION='https://www.loc.gov/collections/jazz-photography-of-william-p-gottlieb/'
RIGHTS=COLLECTION+'about-this-collection/rights-and-access/'
HIGHSMITH='https://www.loc.gov/collections/carol-m-highsmith/'
HIGHSMITH_RIGHTS='https://www.loc.gov/rr/print/res/482_high.html'
HIGHSMITH_CREDIT='Library of Congress, Prints & Photographs Division, photograph by Carol M. Highsmith'
CONTRADICTIONS=('not in the public domain','permission is required','all rights reserved')


def rows(client, collection, query, limit, why):
    data=client.json(endpoint(collection,fo='json',q=query,c=limit),why)
    return [r for r in data.get('results',[]) if not r.get('access_restricted')
            and any('photo' in f.lower() for f in r.get('original_format',[]))]


def advisory_of(record):
    value=record.get('rights_advisory',[])
    return ' '.join(value) if isinstance(value,list) else str(value)


def gottlieb(row, record, category):
    advisory=advisory_of(record)
    if ('mr. gottlieb has dedicated these works to the public domain' not in advisory.lower()
            or any(x in advisory.lower() for x in CONTRADICTIONS)):return None
    urls=[u.split('#')[0] for u in row.get('image_url',[]) if '.jpg' in u.lower()]
    if not urls:return None
    item=asset('loc',record.get('id') or row['id'],row.get('title'),
        '; '.join(row.get('contributor',[])),row['id'],[variant(u,'provider JPEG') for u in reversed(urls)],
        RIGHTS,category,warnings=[advisory,'Limited to Gottlieb photographs; privacy/publicity and intended-use review still apply.'])
    item.update(license='Public domain (Gottlieb dedication)',rights_status='eligible')
    item['attribution']=f"{item['title']} — {item['creator']}. {item['source_page']}. {item['license']}: {RIGHTS}"
    return item


def highsmith(row, record, category):
    advisory=advisory_of(record)
    names=record.get('contributor_names') or []
    if (advisory.strip().rstrip('.').lower()!='no known restrictions on publication'
            or not any(n.lower().startswith('highsmith, carol m') for n in names)):return None
    urls=[u.split('#')[0] for u in row.get('image_url',[]) if '.jpg' in u.lower()]
    if not urls:return None
    iiif=next((u for u in urls if '/full/pct:' in u),None)
    if iiif:
        base=iiif.split('/full/pct:')[0]
        variants=[variant(f'{base}/full/pct:{n}/0/default.jpg',label) for n,label in
                  [(50,'half size, about 3300 px'),(25,'quarter size, about 1600 px'),(100,'full size, about 6600 px')]]
    else:
        variants=[variant(u,'provider JPEG') for u in reversed(urls)]
    page=https(row['id'])
    item=asset('loc',record.get('id') or row['id'],row.get('title'),'Carol M. Highsmith',page,variants,
        HIGHSMITH_RIGHTS,category,warnings=[
            'The photographer placed her photographs in the public domain; a sculpture, mural or other work of art in '
            'the picture can still be protected by its own author.',
            'People, brands and private property in the picture still need an intended-use review. Places are in the United States.'])
    item.update(license='Public domain (Highsmith dedication)',rights_status='eligible')
    number=record.get('digital_id') or []
    number=str(number[0] if isinstance(number,list) and number else number or record.get('id') or '')
    number=re.split(r'\s+(?:https?:)?//',number)[0]  # the field also carries the handle URL
    item['attribution']=f"{item['title']} — {HIGHSMITH_CREDIT} [{number}]. {page}. {item['license']}: {HIGHSMITH_RIGHTS}"
    return item


def search(client, query, category, limit):
    found=[(gottlieb,r) for r in rows(client,COLLECTION,query,limit,
               'Search the documented Gottlieb collection, whose photographs have an explicit public-domain dedication')]
    found+=[(highsmith,r) for r in rows(client,HIGHSMITH,query,limit,
               'Search the Carol M. Highsmith Archive, whose photographs the photographer placed in the public domain')]
    terms=query_terms(query)
    found.sort(key=lambda pair:-match_score(terms,pair[1].get('title','')))  # stable: provider order breaks ties
    results=[]
    for build,row in found:
        if len(results)>=limit:break
        detail=client.json(endpoint(https(row['id']),fo='json',at='item'),
            'Read the rights statement of this photograph; both collections can hold other material')
        item=build(row,detail.get('item',{}),category)
        if item:results.append(item)
    return results
