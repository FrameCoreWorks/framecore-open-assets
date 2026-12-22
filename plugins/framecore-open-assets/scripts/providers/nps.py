"""US National Park Service sound libraries (Yellowstone and Rocky Mountain): recorded wildlife, water and weather.

Both library pages state that the recordings are in the public domain and may be downloaded and used without
limitation, and ask for credit to the National Park Service. Read 2026-12-22. The index of 312 files was built
from the individual sound pages that day and is embedded, so a search makes no request; only the chosen MP3 is
fetched from www.nps.gov.
"""
from core import asset, variant, PDM, query_terms, match_score as score

BASE = 'https://www.nps.gov/nps-audiovideo/legacy/mp3/'
PAGE = 'https://www.nps.gov/%s/learn/photosmultimedia/%s.htm'
PARKS = {'yell': 'Yellowstone National Park', 'romo': 'Rocky Mountain National Park'}
INDEX = r"""
romo|sounds-ambient-soundscapes|Natural Soundscapes of Rocky Mountain National Park: Dawn Soundscape from Big Meadows|imr/avElement/romo-DawnAmbientROMO6816BigMeadowsFinal1.mp3|J. Job
romo|sounds-ambient-soundscapes|Natural Soundscapes of Rocky Mountain National Park: Dawn Soundscape from the Sun Valley Trail|imr/avElement/romo-DawnAmbientROMO6916SunValleyTrailFinal1.mp3|J. Job
romo|sounds-ambient-soundscapes|Natural Soundscapes of Rocky Mountain National Park: Dawn Wetland Soundscape from Moraine Park|imr/avElement/romo-MoraineWetlandAmbientROMO51816Final1.mp3|J. Job
romo|sounds-ambient-soundscapes|Natural Soundscapes of Rocky Mountain National Park: Evening Soundscape from Moraine Park|imr/avElement/romo-MoraineParkAmbient51916Final1.mp3|J. Job
romo|sounds-ambient-soundscapes|Natural Soundscapes of Rocky Mountain National Park: Forest Soundscape from Lawn Lake|imr/avElement/romo-ForestAmbientNearLawnLakeROMO52616Final1.mp3|J. Job
romo|sounds-ambient-soundscapes|Natural Soundscapes of Rocky Mountain National Park: Morning Soundscape from Finch Lake|imr/avElement/romo-FinchLakeAmbientROMO62016Final1.mp3|J. Job
romo|sounds-ambient-soundscapes|Natural Soundscapes of Rocky Mountain National Park: Stream Soundscape from the Black Canyon Trail|imr/avElement/romo-StreamAmbientROMO52516BlackCanyonTrailFinal1.mp3|J. Job
romo|sounds-ambient-soundscapes|Natural Soundscapes of Rocky Mountain National Park: Thunderstorm Soundscape from Hollowell Park|imr/avElement/romo-ThunderstormROMO662017HollowellPark1.mp3|J. Job
romo|sounds-ambient-soundscapes|Natural Soundscapes of Rocky Mountain National Park: Thunderstorm Soundscape from the Black Canyon Trail|imr/avElement/romo-ThunderstormAmbientROMO52616BlackCanyonTrail1.mp3|J. Job
romo|sounds-ambient-soundscapes|Natural Soundscapes of Rocky Mountain National Park: Thunderstorm Soundscape from the Sunrise Campsite|imr/avElement/romo-ThunderstormAmbientROMO6716SunriseSite2Final.mp3|J. Job
romo|sounds-ambient-soundscapes|Natural Soundscapes of Rocky Mountain National Park: Thunderstorm, Rain and Hail Soundscape from the Sunrise Campsite|imr/avElement/romo-ThunderstormAmbientROMO6716SunriseSiteFinalwav.mp3|J. Job
romo|sounds-ambient-soundscapes|Natural Soundscapes of Rocky Mountain National Park: Tundra Soundscape from Medicine Bow Trailhead|imr/avElement/romo-TundraAmbientROMO6916MedicineBowTrailFinal1.mp3|J. Job
romo|sounds-ambient-soundscapes|Natural Soundscapes of Rocky Mountain National Park: Wind Soundscape from Gem Lake|imr/avElement/romo-WindAmbientGemLakeROMO52516Final1.mp3|J. Job
romo|sounds-americancrow|American Crow (call)|imr/avElement/romo-AMCRROMO6242015CubLakeTrail.mp3|J. Job
romo|sounds-americanpipit|American Pipit (call)|imr/avElement/romo-AMPIROMO5192016UpperBeaverMeadows.mp3|J. Job
romo|sounds-americanpipit|American Pipit (song)|imr/avElement/romo-AMPIROMO6232015TrailRidgeRd.mp3|J. Job
romo|sounds-americanrobin|American Robin (call)|imr/avElement/romo-AMROROMO5302017UpperBeaverMeadows.mp3|J. Job
romo|sounds-americanrobin|American Robin (song)|imr/avElement/romo-AMROROMO5182016HollowellParkTrail.mp3|J. Job
romo|sounds-americanrobin|American Robin (song)|imr/avElement/romo-AMROROMO6222016EastInlet.mp3|J. Job
romo|sounds-americanthreetoedwoodpecker|American Three-toed Woodpecker (drum)|imr/avElement/romo-ATTWROMO06292015EmeraldLakeTrail.mp3|J. Job
romo|sounds-americanthreetoedwoodpecker|American Three-toed Woodpecker (drum)|imr/avElement/romo-ATTWROMO5302017BeaverPonds.mp3|J. Job
romo|sounds-americanthreetoedwoodpecker|American Three-toed Woodpecker (drum)|imr/avElement/romo-ATTWROMO6232015GreenMountainTrail.mp3|J. Job
romo|sounds-audubonswarbler|Yellow-rumped Warbler (Audubon's Warbler subspecies): Audubon's Warbler (song)|imr/avElement/romo-AUWA2ROMO6222015GemLakeTrail.mp3|J. Job
romo|sounds-audubonswarbler|Yellow-rumped Warbler (Audubon's Warbler subspecies): Audubon's Warbler (song)|imr/avElement/romo-AUWAROMO5232017MorainePark.mp3|J. Job
romo|sounds-audubonswarbler|Yellow-rumped Warbler (Audubon's Warbler subspecies): Audubon's Warbler (song)|imr/avElement/romo-AUWAROMO5262016BlackCanyonTrail.mp3|J. Job
romo|sounds-audubonswarbler|Yellow-rumped Warbler (Audubon's Warbler subspecies): Audubon's Warbler (song)|imr/avElement/romo-AUWAROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-audubonswarbler|Yellow-rumped Warbler (Audubon's Warbler subspecies): Audubon's Warbler (song)|imr/avElement/romo-AUWAROMO612016FinchLakeTrail.mp3|J. Job
romo|sounds-audubonswarbler|Yellow-rumped Warbler (Audubon's Warbler subspecies): Audubon's Warbler (song)|imr/avElement/romo-AUWAROMO6222015GemLakeTrail.mp3|J. Job
romo|sounds-audubonswarbler|Yellow-rumped Warbler (Audubon's Warbler subspecies): Audubon's Warbler (song)|imr/avElement/romo-AUWAROMO6232015GreenMountainTrail.mp3|J. Job
romo|sounds-audubonswarbler|Yellow-rumped Warbler (Audubon's Warbler subspecies): Audubon's Warbler (song)|imr/avElement/romo-AUWAROMO682016BigMeadows.mp3|J. Job
romo|sounds-barnswallow|Barn Swallow (song)|imr/avElement/romo-BASW2ROMO5302017CubLakeTrailhead.mp3|J. Job
romo|sounds-barnswallow|Barn Swallow (song)|imr/avElement/romo-BASWROMO5302017CubLakeTrailhead.mp3|J. Job
romo|sounds-beltedkingfisher|Belted Kingfisher (call)|imr/avElement/romo-BEKI2ROMO5302017BeaverPonds.mp3|J. Job
romo|sounds-beltedkingfisher|Belted Kingfisher (call)|imr/avElement/romo-BEKI4ROMO5302017BeaverPonds.mp3|J. Job
romo|sounds-beltedkingfisher|Belted Kingfisher (call)|imr/avElement/romo-BEKIROMO5302017BeaverPonds.mp3|J. Job
romo|sounds-black-headedgrosbeak|Black-headed Grosbeak (song)|imr/avElement/romo-BHGR2ROMO5312017AlluvialFan.mp3|J. Job
romo|sounds-black-headedgrosbeak|Black-headed Grosbeak (song)|imr/avElement/romo-BHGR3ROMO5312017AlluvialFan.mp3|J. Job
romo|sounds-blackbilledmagpie|Black-billed Magpie (call)|imr/avElement/romo-BBMA2ROMO6242015MorainePark.mp3|J. Job
romo|sounds-blackbilledmagpie|Black-billed Magpie (call)|imr/avElement/romo-BBMAROMO6242015MorainePark.mp3|J. Job
romo|sounds-brewerssparrow|Brewer's Sparrow (song)|imr/avElement/romo-BRSPROMO5302017BeaverPonds.mp3|J. Job
romo|sounds-brewerssparrow|Brewer's Sparrow (song)|imr/avElement/romo-BRSPROMO6242015UpperBeaverMeadows.mp3|J. Job
romo|sounds-broadtailedhummingbird|Broad-tailed Hummingbird (buzz)|imr/avElement/romo-BTAHROMO6222015CowCreekTrail.mp3|J. Job
romo|sounds-broadtailedhummingbird|Broad-tailed Hummingbird (call and buzz)|imr/avElement/romo-BTAHROMO612016WildBasinMoraine.mp3|J. Job
romo|sounds-broadtailedhummingbird|Broad-tailed Hummingbird (call)|imr/avElement/romo-BTAHROMO5192016AlluvialFan.mp3|J. Job
romo|sounds-broadtailedhummingbird|Broad-tailed Hummingbird (call)|imr/avElement/romo-BTAHROMO5252016CowCreekTrail.mp3|J. Job
romo|sounds-broadtailedhummingbird|Broad-tailed Hummingbird (call)|imr/avElement/romo-BTAHROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-cassinsfinch|Cassin's Finch (song)|imr/avElement/romo-CAFI5ROMO662017HollowellPark.mp3|J. Job
romo|sounds-cassinsfinch|Cassin's Finch (song)|imr/avElement/romo-CAFIROMO06292015MorainePark.mp3|J. Job
romo|sounds-chippingsparrow|Chipping Sparrow (song)|imr/avElement/romo-CHSPROMO5192016Horseshoe.mp3|J. Job
romo|sounds-chippingsparrow|Chipping Sparrow (song)|imr/avElement/romo-CHSPROMO6152015CowCreekTrail.mp3|J. Job
romo|sounds-clarksnutcracker|Clark's Nutcracker (call)|imr/avElement/romo-CLNUROMO5252016GemLakeTrail.mp3|J. Job
romo|sounds-clarksnutcracker|Clark's Nutcracker (call)|imr/avElement/romo-CLNUROMO5252016GemLakeTrail2.mp3|J. Job
romo|sounds-commonraven|Common Raven (call)|imr/avElement/romo-CORAROMO5312016PineridgeCampsite1.mp3|J. Job
romo|sounds-commonraven|Common Raven (call)|imr/avElement/romo-CORAROMO6222015CubLakeTrail.mp3|J. Job
romo|sounds-commonraven|Common Raven (call)|imr/avElement/romo-CORAROMO6242015MoraineParkCampground.mp3|J. Job
romo|sounds-cordilleranflycatcher|Cordilleran Flycatcher (call)|imr/avElement/romo-COFLROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-cordilleranflycatcher|Cordilleran Flycatcher (song)|imr/avElement/romo-COFLROMO6222015GemLakeTrail.mp3|J. Job
romo|sounds-darkeyedjunco|Dark-eyed Junco (Gray-headed Subspecies) (song)|imr/avElement/romo-GHJUROMO6222015GemLakeTrail1.mp3|J. Job
romo|sounds-darkeyedjunco|Dark-eyed Junco (song)|imr/avElement/romo-DEJUROMO5252016BlackCanyonTrail.mp3|J. Job
romo|sounds-darkeyedjunco|Dark-eyed Junco (song)|imr/avElement/romo-DEJUROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-downywoodpecker|Downy Woodpecker (call)|imr/avElement/romo-DOWOROMO672017MillCreekBasin.mp3|J. Job
romo|sounds-duskyflycatcher|Dusky Flycatcher (call)|imr/avElement/romo-DUFLROMO6242015CubLakeTrail.mp3|J. Job
romo|sounds-duskyflycatcher|Dusky Flycatcher (song)|imr/avElement/romo-DUFLROMO622016WildBasinMoraine.mp3|J. Job
romo|sounds-europeanstarling|European Starling (song)|imr/avElement/romo-EUSTROMO5292017MorainePark.mp3|J. Job
romo|sounds-foxsparrow|Fox Sparrow (song)|imr/avElement/romo-FOSP3ROMO5312017AlluvialFan.mp3|J. Job
romo|sounds-foxsparrow|Fox Sparrow (song)|imr/avElement/romo-FOSPROMO5192016AlluvialFan.mp3|J. Job
romo|sounds-foxsparrow|Fox Sparrow (song)|imr/avElement/romo-FOSPROMO5312017AlluvialFan.mp3|J. Job
romo|sounds-goldencrownedkinglet|Golden-crowned Kinglet (call)|imr/avElement/romo-GCKIROMO5182016HollowellParkTrail.mp3|J. Job
romo|sounds-goldencrownedkinglet|Golden-crowned Kinglet (song)|imr/avElement/romo-GCKIROMO5252016GemLakeTrail.mp3|J. Job
romo|sounds-greentailedtowhee|Green-tailed Towhee (song and call)|imr/avElement/romo-GTTO3ROMO5302017UpperBeaverMeadows.mp3|J. Job
romo|sounds-greentailedtowhee|Green-tailed Towhee (song and call)|imr/avElement/romo-GTTOROMO06302015HollowellPark.mp3|J. Job
romo|sounds-greentailedtowhee|Green-tailed Towhee (song)|imr/avElement/romo-GTTO2ROMO5292017CubLakeTrail.mp3|J. Job
romo|sounds-greentailedtowhee|Green-tailed Towhee (song)|imr/avElement/romo-GTTOROMO5192016AlluvialFan.mp3|J. Job
romo|sounds-greentailedtowhee|Green-tailed Towhee (song)|imr/avElement/romo-GTTOROMO5252016GemLakeTrail.mp3|J. Job
romo|sounds-greentailedtowhee|Green-tailed Towhee (song)|imr/avElement/romo-GTTOROMO6222015CowCreekTrail.mp3|J. Job
romo|sounds-hairywoodpecker|Hairy Woodpecker (call and rattle call)|imr/avElement/romo-HAWOROMO5292017CubLakeTrail.mp3|J. Job
romo|sounds-hairywoodpecker|Hairy Woodpecker (call)|imr/avElement/romo-HAWOROMO5302017UpperBeaverMeadows.mp3|J. Job
romo|sounds-hairywoodpecker|Hairy Woodpecker (call)|imr/avElement/romo-HAWOROMO6102015FernLakeTrail1.mp3|J. Job
romo|sounds-hairywoodpecker|Hairy Woodpecker (drum)|imr/avElement/romo-HAWO2ROMO5302017BeaverPonds.mp3|J. Job
romo|sounds-hammondsflycatcher|Hammond's Flycatcher (call)|imr/avElement/romo-HAFLROMO5242016PeregrineSite.mp3|J. Job
romo|sounds-hammondsflycatcher|Hammond's Flycatcher (song)|imr/avElement/romo-HAFLROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-hermitthrush|Hermit Thrush (song)|imr/avElement/romo-HETHROMO5252016GemLakeTrail.mp3|J. Job
romo|sounds-hermitthrush|Hermit Thrush (song)|imr/avElement/romo-HETHROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-hermitthrush|Hermit Thrush (song)|imr/avElement/romo-HETHROMO612016AllensParkTrail.mp3|J. Job
romo|sounds-hermitthrush|Hermit Thrush (song)|imr/avElement/romo-HETHROMO6232015GreenMountainTrail.mp3|J. Job
romo|sounds-hermitthrush|Hermit Thrush (song)|imr/avElement/romo-HETHROMO672017BierstadtLake.mp3|J. Job
romo|sounds-housewren|House Wren (call)|imr/avElement/romo-HOWRROMO6242015CubLakeTrail.mp3|J. Job
romo|sounds-housewren|House Wren (song)|imr/avElement/romo-HOWRROMO5252016CowCreekTrail1.mp3|J. Job
romo|sounds-housewren|House Wren (song)|imr/avElement/romo-HOWRROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-housewren|House Wren (song)|imr/avElement/romo-HOWRROMO6222015BridalVeilFallsTrail.mp3|J. Job
romo|sounds-lincolnssparrow|Lincoln's Sparrow (song)|imr/avElement/romo-LISPROMO06292015EmeraldLakeTrail.mp3|J. Job
romo|sounds-lincolnssparrow|Lincoln's Sparrow (song)|imr/avElement/romo-LISPROMO6222015CowCreekTrail.mp3|J. Job
romo|sounds-lincolnssparrow|Lincoln's Sparrow (song)|imr/avElement/romo-LISPROMO6242015CubLakeTrail.mp3|J. Job
romo|sounds-macgillivrayswarbler|MacGillivray's Warbler (song)|imr/avElement/romo-MCWA3ROMO5292017CubLakeTrail.mp3|J. Job
romo|sounds-macgillivrayswarbler|MacGillivray's Warbler (song)|imr/avElement/romo-MCWAROMO5292017CubLakeTrail.mp3|J. Job
romo|sounds-macgillivrayswarbler|MacGillivray's Warbler (song)|imr/avElement/romo-MCWAROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-macgillivrayswarbler|MacGillivray's Warbler (song)|imr/avElement/romo-MGWAROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-macgillivrayswarbler|MacGillivray's Warbler (song)|imr/avElement/romo-MGWAROMO6222015CowCreekTrail.mp3|J. Job
romo|sounds-macgillivrayswarbler|MacGillivray's Warbler (song)|imr/avElement/romo-MGWAROMO6222015CubLakeTrail.mp3|J. Job
romo|sounds-macgillivrayswarbler|MacGillivray's Warbler (song)|imr/avElement/romo-MGWAROMO6222015GemLakeTrail.mp3|J. Job
romo|sounds-mallard|Mallard (call)|imr/avElement/romo-MALLROMO672017BierstadtLake.mp3|J. Job
romo|sounds-mountainbluebird|Mountain Bluebird (call)|imr/avElement/romo-MOBLROMO5232017UppearBeaverMeadows.mp3|J. Job
romo|sounds-mountainbluebird|Mountain Bluebird (song)|imr/avElement/romo-MOBLROMO5252016TwinOwl.mp3|J. Job
romo|sounds-mountainbluebird|Mountain Bluebird (song)|imr/avElement/romo-MOBLROMO5292017MorainePark.mp3|J. Job
romo|sounds-mountainchickadee|Mountain Chickadee (call)|imr/avElement/romo-MOCHROMO5182016HollowellParkTrail.mp3|J. Job
romo|sounds-mountainchickadee|Mountain Chickadee (call)|imr/avElement/romo-MOCHROMO5252016GemLake.mp3|J. Job
romo|sounds-mountainchickadee|Mountain Chickadee (call)|imr/avElement/romo-MOCHROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-mountainchickadee|Mountain Chickadee (call)|imr/avElement/romo-MOCHROMO6242015CubLakeTrail.mp3|J. Job
romo|sounds-northernflicker|Northern Flicker (call)|imr/avElement/romo-NOFLROMO06292015MorainePark.mp3|J. Job
romo|sounds-northernflicker|Northern Flicker (call)|imr/avElement/romo-NOFLROMO5252016CowCreekTrail.mp3|J. Job
romo|sounds-olivesidedflycatcher|Olive-sided Flycatcher (song)|imr/avElement/romo-OSFL2ROMO5312017UpperBeaverMeadows.mp3|J. Job
romo|sounds-olivesidedflycatcher|Olive-sided Flycatcher (song)|imr/avElement/romo-OSFLROMO682016SunValleyTrail.mp3|J. Job
romo|sounds-pinesiskin|Pine Siskin (call)|imr/avElement/romo-PISIROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-pinesiskin|Pine Siskin (call)|imr/avElement/romo-PISIROMO682016SunValleyTrail.mp3|J. Job
romo|sounds-pinesiskin|Pine Siskin (song and call)|imr/avElement/romo-PISIROMO5292017MorainePark.mp3|J. Job
romo|sounds-pinesiskin|Pine Siskin (song)|imr/avElement/romo-PISI2ROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-pinesiskin|Pine Siskin (song)|imr/avElement/romo-PISI2ROMO6222015BridalVeilFallsTrail1.mp3|J. Job
romo|sounds-pinesiskin|Pine Siskin (song)|imr/avElement/romo-PISIROMO6222015BridalVeilFallsTrail.mp3|J. Job
romo|sounds-plumbeousvireo|Plumbeous Vireo (song)|imr/avElement/romo-PLVIROMO662017HollowellPark.mp3|J. Job
romo|sounds-pygmynuthatch|Pygmy Nuthatch (call)|imr/avElement/romo-PYNU2ROMO5302017UpperBeaverMeadows.mp3|J. Job
romo|sounds-pygmynuthatch|Pygmy Nuthatch (call)|imr/avElement/romo-PYNUROMO5192016UpperBeaverMeadows.mp3|J. Job
romo|sounds-pygmynuthatch|Pygmy Nuthatch (call)|imr/avElement/romo-PYNUROMO5302017UpperBeaverMeadows.mp3|J. Job
romo|sounds-redbreastednuthatch|Red-breasted Nuthatch (call and|imr/avElement/romo-RBNUROMO6232015SunValleyTrail.mp3|J. Job
romo|sounds-redbreastednuthatch|Red-breasted Nuthatch (call)|imr/avElement/romo-RBNUROMO5262016BlackCanyonTrail.mp3|J. Job
romo|sounds-redbreastednuthatch|Red-breasted Nuthatch (call)|imr/avElement/romo-RBNUROMO6222015GemLakeTrail.mp3|J. Job
romo|sounds-redbreastednuthatch|Red-breasted Nuthatch (|imr/avElement/romo-RBNUROMO6102015SpruceLakeTrail.mp3|J. Job
romo|sounds-redbreastednuthatch|Red-breasted Nuthatch (|imr/avElement/romo-RBNUROMO612016AllensParkTrail.mp3|J. Job
romo|sounds-redcrossbill|Red Crossbill (call)|imr/avElement/romo-RECRROMO6222015CowCreekTrail.mp3|J. Job
romo|sounds-rednapedsapsucker|Red-naped Sapsucker (drum)|imr/avElement/romo-RNSAROMO5192016Horshoe.mp3|J. Job
romo|sounds-rednapedsapsucker|Red-naped Sapsucker (|imr/avElement/romo-RNSA2ROMO5292017CubLakeTrail.mp3|J. Job
romo|sounds-redwingedblackbird|Red-winged Blackbird (song and call)|imr/avElement/romo-RWBB2ROMO6242015CubLakeTrail.mp3|J. Job
romo|sounds-redwingedblackbird|Red-winged Blackbird (song and call)|imr/avElement/romo-RWBBROMO5182016MorainePark.mp3|J. Job
romo|sounds-rubycrownedkinglet|Ruby-crowned Kinglet (song)|imr/avElement/romo-RCKI2ROMO672017MillCreekBasin.mp3|J. Job
romo|sounds-rubycrownedkinglet|Ruby-crowned Kinglet (song)|imr/avElement/romo-RCKIROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-rubycrownedkinglet|Ruby-crowned Kinglet (song)|imr/avElement/romo-RCKIROMO6222015CowCreekTrail.mp3|J. Job
romo|sounds-savannahsparrow|Savannah Sparrow (song)|imr/avElement/romo-SASPROMO6242015UpperBeaverMeadows.mp3|J. Job
romo|sounds-savannahsparrow|Savannah Sparrow (song)|imr/avElement/romo-SASPROMO692016CoyoteValleyTrail.mp3|J. Job
romo|sounds-songsparrow|Song Sparrow (song)|imr/avElement/romo-SOSP4ROMO662017HollowellPark.mp3|J. Job
romo|sounds-songsparrow|Song Sparrow (song)|imr/avElement/romo-SOSPROMO6242015CubLakeTrail.mp3|J. Job
romo|sounds-spottedsandpiper|Spotted Sandpiper (call)|imr/avElement/romo-SPSAROMO5292017Endovalley.mp3|J. Job
romo|sounds-stellersjay|Steller's Jay (call)|imr/avElement/romo-STJA2ROMO662017HollowellPark.mp3|J. Job
romo|sounds-stellersjay|Steller's Jay (call)|imr/avElement/romo-STJAROMO06302015HollowellPark.mp3|J. Job
romo|sounds-stellersjay|Steller's Jay (call)|imr/avElement/romo-STJAROMO5252016TwinOwl.mp3|J. Job
romo|sounds-stellersjay|Steller's Jay (call)|imr/avElement/romo-STJAROMO6232015GreenMountainTrail.mp3|J. Job
romo|sounds-stellersjay|Steller's Jay (call)|imr/avElement/romo-STJAROMO662017HollowellPark.mp3|J. Job
romo|sounds-stellersjay|Steller's Jay (song)|imr/avElement/romo-STJAROMO5192016AlluvialFan.mp3|J. Job
romo|sounds-stellersjay|Steller's Jay (song)|imr/avElement/romo-STJAROMO5312017AlluvialFan.mp3|J. Job
romo|sounds-swainsonsthrush|Swainson's Thrush (call and song)|imr/avElement/romo-SWTHROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-townsendssolitaire|Townsend's Solitaire (call)|imr/avElement/romo-TOSO2ROMO5262016BlackCanyonTrail.mp3|J. Job
romo|sounds-townsendssolitaire|Townsend's Solitaire (call)|imr/avElement/romo-TOSOROMO5182016HollowellParkTrail.mp3|J. Job
romo|sounds-townsendssolitaire|Townsend's Solitaire (song)|imr/avElement/romo-TOSOROMO5192016HollowellPark.mp3|J. Job
romo|sounds-townsendssolitaire|Townsend's Solitaire (song)|imr/avElement/romo-TOSOROMO5262016BlackCanyonTrail.mp3|J. Job
romo|sounds-vespersparrow|Vesper Sparrow (song)|imr/avElement/romo-VESP2ROMO5192016UpperBeaverMeadows.mp3|J. Job
romo|sounds-violetgreenswallow|Violet-green Swallow (call)|imr/avElement/romo-VGSW2ROMO5192016AlluvialFan.mp3|J. Job
romo|sounds-violetgreenswallow|Violet-green Swallow (call)|imr/avElement/romo-VGSW3ROMO5192016AlluvialFan.mp3|J. Job
romo|sounds-violetgreenswallow|Violet-green Swallow (call)|imr/avElement/romo-VGSWROMO5302017UpperBeaverMeadows.mp3|J. Job
romo|sounds-violetgreenswallow|Violet-green Swallow (call)|imr/avElement/romo-VGSWROMO6242015UpperBeaverMeadows.mp3|J. Job
romo|sounds-warblingvireo|Warbling Vireo (song)|imr/avElement/romo-WAVI2ROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-warblingvireo|Warbling Vireo (song)|imr/avElement/romo-WAVIROMO5302017CubLakeTrail.mp3|J. Job
romo|sounds-warblingvireo|Warbling Vireo (song)|imr/avElement/romo-WAVIROMO6102015FernLakeTrail.mp3|J. Job
romo|sounds-warblingvireo|Warbling Vireo (song)|imr/avElement/romo-WAVIROMO6222015BridalVeilFallsTrail.mp3|J. Job
romo|sounds-warblingvireo|Warbling Vireo (song)|imr/avElement/romo-WAVIROMO6222016EastInlet.mp3|J. Job
romo|sounds-westerntanager|Western Tanager (call)|imr/avElement/romo-WETAROMO5302017BeaverPonds.mp3|J. Job
romo|sounds-westerntanager|Western Tanager (song)|imr/avElement/romo-WETA2ROMO6222015BridalVeilFallsTrail.mp3|J. Job
romo|sounds-westerntanager|Western Tanager (song)|imr/avElement/romo-WETA3ROMO6222015BridalVeilFallsTrail.mp3|J. Job
romo|sounds-westerntanager|Western Tanager (song)|imr/avElement/romo-WETAROMO06302015HollowellPark.mp3|J. Job
romo|sounds-westerntanager|Western Tanager (song)|imr/avElement/romo-WETAROMO5252016CowCreekTrail.mp3|J. Job
romo|sounds-westerntanager|Western Tanager (song)|imr/avElement/romo-WETAROMO6222015BridalVeilFallsTrail.mp3|J. Job
romo|sounds-westerntanager|Western Tanager (song)|imr/avElement/romo-WETAROMO6222015CubLakeTrail.mp3|J. Job
romo|sounds-westerntanager|Western Tanager (song)|imr/avElement/romo-WETAROMO6222016EastInlet.mp3|J. Job
romo|sounds-westernwoodpewee|Western Wood-pewee (song)|imr/avElement/romo-WEWP3ROMO662017HollowellPark.mp3|J. Job
romo|sounds-whitebreastednuthatch|White-breasted Nuthatch (call)|imr/avElement/romo-WBNUROMO5192016AlluvialFan.mp3|J. Job
romo|sounds-whitebreastednuthatch|White-breasted Nuthatch (call)|imr/avElement/romo-WBNUROMO662017HollowellPark.mp3|J. Job
romo|sounds-whitecrownedsparrow|White-crowned Sparrow (song)|imr/avElement/romo-WCSP2ROMO6222015MorainePark.mp3|J. Job
romo|sounds-whitecrownedsparrow|White-crowned Sparrow (song)|imr/avElement/romo-WCSP2ROMO6232016MedicineBowCurve.mp3|J. Job
romo|sounds-whitecrownedsparrow|White-crowned Sparrow (song)|imr/avElement/romo-WCSPROMO5292017MorainePark.mp3|J. Job
romo|sounds-whitecrownedsparrow|White-crowned Sparrow (song)|imr/avElement/romo-WCSPROMO5302017MorainePark.mp3|J. Job
romo|sounds-whitecrownedsparrow|White-crowned Sparrow (song)|imr/avElement/romo-WCSPROMO6222015MorainePark.mp3|J. Job
romo|sounds-wildlife-soundscapes|Wildlife Sounds and Soundscapes: Bull Elk glug|imr/avElement/romo-20170923ROMOMorainParkExerpt-ElkGlug.mp3|J. Job
romo|sounds-wildlife-soundscapes|Wildlife Sounds and Soundscapes: Bull Elk with bush during the fall rut|imr/avElement/romo-20170923ROMOMorainParkExerpt-ElkBushBugle.mp3|J. Job
romo|sounds-wildlife-soundscapes|Wildlife Sounds and Soundscapes: Coyote and Elk in Moraine Park|imr/avElement/romo-20170923ROMOMoraineParkExerpt-CoyoteBarkElkBugle.mp3|J. Job
romo|sounds-wildlife-soundscapes|Wildlife Sounds and Soundscapes: Coyotes and Red-winged Blackbirds in Moraine Park|imr/avElement/romo-CoyotesHowlingROMO5302017MorainePark.mp3|J. Job
romo|sounds-wildlife-soundscapes|Wildlife Sounds and Soundscapes: Elk alarm bark|imr/avElement/romo-20170923ROMOMoraineParkExerpt-ElkBark.mp3|J. Job
romo|sounds-wildlife-soundscapes|Wildlife Sounds and Soundscapes: Elk mew, bugle and glug|imr/avElement/romo-20170923ROMOMoraineParkExerpt-ElkGlugBugleMew.mp3|J. Job
romo|sounds-wildlife-soundscapes|Wildlife Sounds and Soundscapes: Elk mew|imr/avElement/romo-20170923ROMOMoraineParkExerpt-ElkMews.mp3|J. Job
romo|sounds-wildlife-soundscapes|Wildlife Sounds and Soundscapes: Moraine Park at dawn during the fall rut soundscape featuring Elk and Coyotes|imr/avElement/romo-DawnElkRutROMOMorainePark09232017.mp3|J. Job
romo|sounds-wildlife-soundscapes|Wildlife Sounds and Soundscapes: Pine Squirrel|imr/avElement/romo-RedSquirrelROMO662017HollowellPark.mp3|J. Job
romo|sounds-wildlife-soundscapes|Wildlife Sounds and Soundscapes: Western Chorus Frogs in Moraine Park|imr/avElement/romo-MoraineParkWesternchorusfrogsROMO51916Final.mp3|J. Job
romo|sounds-wildturkey|Wild Turkey (gobble)|imr/avElement/romo-WITU2ROMO5192016AlluvialFan.mp3|J. Job
romo|sounds-wildturkey|Wild Turkey (gobble)|imr/avElement/romo-WITUROMO5192016AlluvialFan.mp3|J. Job
romo|sounds-williamsonssapsucker|Williamson's Sapsucker (drum)|imr/avElement/romo-WISAROMO06302015HollowellPark.mp3|J. Job
romo|sounds-wilsonssnipe|Wilson's Snipe (call)|imr/avElement/romo-WISN2ROMO6222015MorainePark.mp3|J. Job
romo|sounds-wilsonssnipe|Wilson's Snipe (call)|imr/avElement/romo-WISN3ROMO6222015MorainePark.mp3|J. Job
romo|sounds-wilsonssnipe|Wilson's Snipe (call)|imr/avElement/romo-WISNROMO5192016AlluvialFan.mp3|J. Job
romo|sounds-wilsonssnipe|Wilson's Snipe (wing sounds and call)|imr/avElement/romo-WISNROMO6222015MorainePark.mp3|J. Job
romo|sounds-wilsonssnipe|Wilson's Snipe (wing sounds)|imr/avElement/romo-WISN4ROMO6222015MorainePark.mp3|J. Job
romo|sounds-wilsonswarbler|Wilson's Warbler (song)|imr/avElement/romo-WIWAROMO5192016AlluvialFan.mp3|J. Job
romo|sounds-wilsonswarbler|Wilson's Warbler (song)|imr/avElement/romo-WIWAROMO5312017AlluvialFan.mp3|J. Job
romo|sounds-wilsonswarbler|Wilson's Warbler (song)|imr/avElement/romo-WIWAROMO6102015FernLakeTrail.mp3|J. Job
yell|grizzlysounds|Grizzly Bear (vocalizations)|imr/avElement/yell-YELLGrizzlyBearVocalizations20160520Android1.mp3|NPS/Dan Bergum
yell|grizzlysounds|Grizzly Bear Eating|imr/avElement/yell-YELLgrizzlyA20160624SM3031431.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|grizzlysounds|Grizzly Bear Eating|imr/avElement/yell-YELLgrizzlyB20160624SM3031431.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|grizzlysounds|Grizzly Bear's Roar|imr/avElement/yell-YELLgrizzlyC20160626SM303143.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|grizzlysounds|Grizzly bear (eating)|imr/avElement/yell-GrizzlyEating010315.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|magpiesounds|Black-Billed Magpie: Magpie|imr/avElement/yell-YELLBBMA20160625094526SM3.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-americancoots|American Coots|imr/avElement/yell-YELLAMCO20160914T10ms.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-americanrobins|American Robin|imr/avElement/yell-YELLAMRO20160506SM3.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-anemone-geysers|Anemone Geysers: Big Anemone Geyser (draining)|imr/avElement/yell-030106GeyserHillAnemoneGeyserDrainingSonyM100101.mp3|NPS & MSU Acoustic Atlas/Peter Comley
yell|sounds-anemone-geysers|Anemone Geysers: Big Anemone Geyser|imr/avElement/yell-YELLAnemoneGeyser20150323T02msexcerpt01.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-anemone-geysers|Anemone Group (Big Anemone and Little Anemone Geysers)|imr/avElement/yell-YELLAnemoneGeyser20150323T0201.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-artistpaintpots|Artists Paintpots|imr/avElement/yell-YELLArtistPaintPots141124.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-beehivegeyser|Beehive Geyser (Binaural)|imr/avElement/yell-090101GeyserHillBeehiveEruptionBinaural0101.mp3|NPS & MSU Acoustic Atlas/Peter Comley
yell|sounds-beehivegeyser|Beehive Geyser (Remixed)|imr/avElement/yell-100101BeehiveMix01Fix101.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett and Peter Comley
yell|sounds-beehivegeyser|Beehive Geyser|imr/avElement/yell-YELLBeehiveGeyser20150322T03ms01.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-berylspring|Beryl Spring (Binaural)|imr/avElement/yell-010102BerylSpringBinaural01011.mp3|NPS & MSU Acoustic Atlas/Peter Comley
yell|sounds-berylspring|Beryl Spring|imr/avElement/yell-YELLBerylSpring20150315T45ms013.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-birdchorus|Bird Chorus: Sora, Virginia Rail, Wilson's Snipe|imr/avElement/yell-YELLSORAVIRAWISN20150617T42.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-bisoneating|Bison Eating|imr/avElement/yell-YELLBisonEating150313.mp3|NPS/Jennifer Jerrett
yell|sounds-bison|Bison (bellow)|imr/avElement/yell-YELLMM8K2005914Bison.mp3|NPS/Shan Burson
yell|sounds-bison|Bison (bellow)|imr/avElement/yell-YELLMM8K2005918Bison.mp3|NPS/Shan Burson
yell|sounds-bison|Bison Rut|imr/avElement/YELL-BisonRut-JenniferJerrett.mp3|NPS/Jennifer Jerrett
yell|sounds-blackgrowler|Black Growler Steam Vent (Binaural)|imr/avElement/yell-050301NorrisGeyserBasinBlackGrowlerSteamVentBinaural0101.mp3|NPS/Peter Comley
yell|sounds-blackgrowler|Black Growler Steam Vent|imr/avElement/yell-NorrisBlackGrowler.mp3|NPS/Jennifer Jerrett
yell|sounds-blacksandpool|Black Sand Pool (Binaural)|imr/avElement/yell-020102BlackSandBasinBlackSandPoolImplodingBubblesBinaural0101.mp3|NPS/Peter Comley
yell|sounds-blacksandpool|Black Sand Pool|imr/avElement/yell-YELLBlackSandPool20150323T11ms01.mp3|NPS/Jennifer Jerrett
yell|sounds-canadagoose|Canada Goose: Canada Geese|imr/avElement/yell-YELLCAGE20160914T04ms.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-castlegeyser|Castle Geyser|imr/avElement/yell-CastleGeyser.mp3|NPS/Jennifer Jerrett
yell|sounds-chorusfrogs|Boreal Chorus Frogs|imr/avElement/yell-ChorusFrogs.mp3|NPS/Neal Herbert
yell|sounds-chorusfrogs|Chorus Frogs: Boreal Chorus Frog|imr/avElement/yell-20150427T13BorealfrogSACRWISN.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-cliffgeyser|Cliff Geyser|imr/avElement/yell-CliffGeyser.mp3|NPS/David Restivo
yell|sounds-cliffgeyser|Small Pool Near Cliff Geyser Boardwalk|imr/avElement/yell-020201BlackSandBasinThermalPoolNearCliffsideGeyserOverlookMKH416-3001011.mp3|NPS/Peter Comley
yell|sounds-cliffgeyser|Small Vent Near Cliff Geyser Boardwalk|imr/avElement/yell-020202BlackSandBasinSmallVentNearCliffsideGeyserOverlookMKH416-300201.mp3|NPS/Peter Comley
yell|sounds-commonloon|Common Loon|imr/avElement/yell-YELLCOLO20160913T18ms.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-commonyellowthroat|Common Yellowthroat|imr/avElement/yell-YELLCOYE20160712T08.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-coyote|Coyotes Howling|imr/avElement/yell-Coyotes.mp3|NPS/Neal Herbert
yell|sounds-coyote|Coyotes Howling|imr/avElement/yell-YELLCoyotes150315.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-coyote|Coyotes Howl|imr/avElement/yell-YELLCoyotes20160505SM31.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-dawnchorus|Dawn Chorus|imr/avElement/yell-YELLDawnChorus.mp3|NPS/Jennifer Jerrett
yell|sounds-dipper|American Dipper & Canada Geese|imr/avElement/yell-DipperandGeeseFireholeRiver.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-dragonsmouth|The Dragon's Mouth|imr/avElement/yell-DragonsMouth.mp3|NPS/David Restivo
yell|sounds-earspring|Ear Spring|imr/avElement/yell-EarSpring.mp3|NPS/Jennifer Jerrett
yell|sounds-elk|Bull Elk Bugling Two|imr/avElement/yell-YELLLakeElkRut20160912T15ms.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-elk|Bull Elk Bugling|imr/avElement/yell-YELLLakeElkRut20160913T004ms1.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-elk|Elk Bugle One|imr/avElement/yell-ElkBugle1.mp3|NPS/Neal Herbert
yell|sounds-elk|Elk Bugle Two|imr/avElement/yell-ElkBugle2.mp3|NPS/Neal Herbert
yell|sounds-elk|Elk Calf|imr/avElement/yell-YELLMJ23ElkCalf20051116.mp3|NPS/Shan Burson
yell|sounds-elk|Elk Chorus|imr/avElement/yell-YELLElkChorus150922T04ms01.mp3|NPS/Jennifer Jerrett
yell|sounds-elk|Male Elk Bugling Near Grazing Females|imr/avElement/yell-YELLElkBullandCows20151018T012.mp3|NPS/Jennifer Jerrett
yell|sounds-fire|Maple Fire, 10 am|imr/avElement/yell-YELLMapleFire20160814T04ms3.mp3|NPS/Jennifer Jerrett
yell|sounds-fire|Maple Fire, 12 pm|imr/avElement/yell-YELLMapleFire20160814T08ms.mp3|NPS/Jennifer Jerrett
yell|sounds-fire|Maple Fire, late afternoon|imr/avElement/yell-YELLMapleFire20160814T12ms.mp3|NPS/Jennifer Jerrett
yell|sounds-fountainpaintpots|Fountain Paint Pot|imr/avElement/yell-FountainPaintPot.mp3|NPS/Jennifer Jerrett
yell|sounds-fumaroles|Fumaroles (small)|imr/avElement/yell-NorrisPorcelainBasinFumarolesSmall.mp3|NPS/Jennifer Jerrett
yell|sounds-fumaroles|Fumaroles: Fumarole (large)|imr/avElement/yell-NorrisPorcelainBasinFumerole.mp3|NPS/Jennifer Jerrett
yell|sounds-goldeneagle|Bald Eagle (and American Coots)|imr/avElement/yell-YELLBAEA20160914T12ms.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-goldeneagle|Bald Eagle|imr/avElement/yell-YELLBAEA20160912T07ms.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-goldeneagle|Bald Eagle|imr/avElement/yell-YELLEagle140829.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-grandgeyser|Grand Geyser (Remixed)|imr/avElement/yell-120101GrandMix0101.mp3|NPS/Jennifer Jerrett and Peter Comley
yell|sounds-grandgeyser|Grand Geyser|imr/avElement/yell-090102GeyserHillGrandEruptionMKH416-300101.mp3|NPS/Peter Comley
yell|sounds-grandgeyser|Grand Geyser|imr/avElement/yell-YELLGrandGeyser20150322T11ms.mp3|NPS/Jennifer Jerrett
yell|sounds-horsebackriders|Silver Tip Ranch Horse-Drawn Wagon: Silver Tip Ranch's Horse-Drawn Wagon|imr/avElement/yell-YELLhorsebackriders20150616T06.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-hurricanevent|Hurricane Vent|imr/avElement/yell-050101NorrisGeyserBasinPorcelainBasinOverlookingHurricaneVentBinaural0101.mp3|NPS/Peter Comley
yell|sounds-killdeer|Killdeer|imr/avElement/yell-030404GeyserHillAnemoneKilldeerChorus02M10013.mp3|NPS/Peter Comley
yell|sounds-mountainbluebird|Mountain Bluebird|imr/avElement/yell-YELLMOBL20150617T26.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-oldfaithful|Old Faithful (Remixed)|imr/avElement/yell-00150325YellowstoneOldFaithfulGeyserEruption3Mix3Alt101.mp3|NPS/Jennifer Jerrett and Peter Comley
yell|sounds-oldfaithful|Old Faithful (Stereo)|imr/avElement/yell-YELLOldFaithful20150322T13ms.mp3|NPS/Jennifer Jerrett
yell|sounds-oldfaithful|Old Faithful vs. Low-flying plane|imr/avElement/yell-YELLOldFaithful20150322T02ms.mp3|NPS/Jennifer Jerrett
yell|sounds-oldfaithful|Old Faithful|imr/avElement/yell-OldFaithful11162014.mp3|NPS/Jennifer Jerrett
yell|sounds-puffnstuff|Puff 'n Stuff Geyser|imr/avElement/yell-YELLPuffnStuffGeyser150313.mp3|NPS/Jennifer Jerrett
yell|sounds-raven|Common Raven|imr/avElement/yell-RavenBlackSandBasin.mp3|NPS/David Restivo
yell|sounds-redfox|Red Fox|imr/avElement/yell-YELLMJ23200837redfox.mp3|NPS/Shan Burson
yell|sounds-redsquirrel|Red Squirrel|imr/avElement/yell-YELLSGYredsquirrel2004320.mp3|NPS/Shan Burson
yell|sounds-redwingedblackbird|Red-Winged Blackbird|imr/avElement/yell-YELLredwingedblackbird20150427.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-ruffedgrouse|Ruffed Grouse|imr/avElement/yell-RuffedGrouse.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-sandhillcrane|Sandhill Cranes|imr/avElement/yell-YELLFLBCSACR20075171.mp3|NPS/Shan Burson
yell|sounds-savannahsparrow|Savannah Sparrow|imr/avElement/yell-YELLSavannahSparrow20150617T22.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-sawmillgeyser|Sawmill Geyser|imr/avElement/yell-SawmillGeyser2.mp3|NPS/Jennifer Jerrett
yell|sounds-scissorsspringsgeyser|Scissors Springs (Binaural)|imr/avElement/yell-030202GeyserHillScissorSpringsGeyserBinaural0201.mp3|NPS/Peter Comley
yell|sounds-scissorsspringsgeyser|Scissors Springs|imr/avElement/yell-YELLScissorSpringsGeyser150322001D100.mp3|NPS/Jennifer Jerrett
yell|sounds-singinglake|Singing Lake|imr/avElement/yell-YellowstoneLakeSings.mp3|NPS/Jennifer Jerrett
yell|sounds-snowmobile|Snowmobile|imr/avElement/yell-YELLsnowmobile.mp3|NPS/Shan Burson
yell|sounds-soundscapes|Soundscapes: Chopping Kindling|imr/avElement/yell-YELLChopKindling20160913T0011.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-soundscapes|Soundscapes: Soundscape - Geyser Hill (birds)|imr/avElement/yell-030402GeyserHillNearSulphideSpringBirdsBinaural0101.mp3|NPS/Peter Comley
yell|sounds-soundscapes|Soundscapes: Soundscape - Geyser Hill|imr/avElement/yell-030401GeyserHillStreamOffBoardwalkBackgroundGeyserRumblesAndWindBinaural0101.mp3|NPS/Peter Comley
yell|sounds-soundscapes|Soundscapes: Soundscape - Lake (bull elk bugling)|imr/avElement/yell-YELLLakeElkRut20160913T004ms.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-soundscapes|Soundscapes: Soundscape - Lake|imr/avElement/yell-YELLLakeSoundscape20160913T01ms.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-soundscapes|Soundscapes: Soundscape - Lake|imr/avElement/yell-YELLLakeSoundscape20160914T001ms.mp3|NPS & MSU Acoustic Atlas
yell|sounds-soundscapes|Soundscapes: Soundscape - Lake|imr/avElement/yell-YELLLakeSoundscape20160914T03ms.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-soundscapes|Soundscapes: Soundscape - Lake|imr/avElement/yell-YELLLakeSoundscape20160914T05ms.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-soundscapes|Soundscapes: Soundscape - Lake|imr/avElement/yell-YELLLakeSoundscape20160914T06ms.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-soundscapes|Soundscapes: Soundscape - Lake|imr/avElement/yell-YELLLakeSoundscape20160914T14ms.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-soundscapes|Soundscapes: Soundscape - Lower Geyser Basin (Strong Wind)|imr/avElement/yell-040201LowerGeyserBasinWindInTreesBinaural01011.mp3|NPS/Peter Comley
yell|sounds-soundscapes|Soundscapes: Splitting Wood|imr/avElement/yell-YELLSplitLogs20160913T002.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-soundscapes|Soundscapes: Wind on Peale Island|imr/avElement/yell-YELLCabinSoundsWind20160912T032.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-soundscapes|Soundscapes: Woodstove|imr/avElement/yell-YELLPealeCabinWoodstove20160914T15ms.mp3|NPS & MSU Acoustic Atlas
yell|sounds-spadefoottoad|Spadefoot Toad|imr/avElement/yell-YELLSpadefootToads20150520T14ms.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-spoutergeyser|Spouter Geyser (Roadside Culvert)|imr/avElement/yell-020303BlackSandBasinSpouterRoadsideCulvertBinaural03011.mp3|NPS/Peter Comley
yell|sounds-spoutergeyser|Spouter Geyser with the Grumbler|imr/avElement/yell-020302BlackSandBasinSpouterMainBluePoolAndSurroundingFeaturesBinaural02011.mp3|NPS/Peter Comley
yell|sounds-spoutergeyser|Spouter Geyser|imr/avElement/yell-020301BlackSandBasinSpouterMainBluePoolBinaural01012.mp3|NPS/Peter Comley
yell|sounds-thunder|Thunder (and American robin)|imr/avElement/yell-Thunderandbirds140704.mp3|NPS/Jennifer Jerrett
yell|sounds-townsendssolitaire|Townsend's Solitaire|imr/avElement/yell-YELLTSOL20160506SM3.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-uintagroundsquirrel|Uinta Ground Squirrel|imr/avElement/yell-YELLUintagroundsquirrel20160601T01.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-veterangeyser|Veteran Geyser (close-up)|imr/avElement/yell-050403NorrisGeyserBasinVeteranVentCloseupMKH416-300201.mp3|NPS/Peter Comley
yell|sounds-veterangeyser|Veteran Geyser (pre-eruption)|imr/avElement/yell-VeteranGeyser150313.mp3|NPS/Jennifer Jerrett
yell|sounds-veterangeyser|Veteran Geyser|imr/avElement/yell-050402NorrisGeyserBasinVeteranMKH40-300201.mp3|NPS/Peter Comley
yell|sounds-vixengeyser|Vixen Geyser|imr/avElement/yell-VixenGeyser150313.mp3|NPS/Jennifer Jerrett
yell|sounds-warblingvireo|Warbling Vireos|imr/avElement/yell-YELLWarblingVireoMammoth20150614T29ms.mp3|NPS/Jennifer Jerrett
yell|sounds-westernmeadowlark|Western Meadow Lark|imr/avElement/yell-YELLWEME20150425ms.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-wilsonssnip|Wilson's Snipe|imr/avElement/yell-Snipe.mp3|NPS/Jennifer Jerrett
yell|sounds-wolves|Chorus of Wolves|imr/avElement/yell-YELLWolves20160111T20ms2.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-wolves|Wolves: Wolf Howls Near Passing Car|imr/avElement/yell-YELLWolfvCar20160111T22ms2.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
yell|sounds-wolves|Wolves|imr/avElement/yell-YELLWolvesDec252013.mp3|NPS & MSU Acoustic Atlas/Jennifer Jerrett
"""


def records():
    for line in INDEX.strip().splitlines():
        yield line.split('|')


def search(client, query, category, limit):
    terms = query_terms(query)
    ranked = []
    for park, page, title, path, recordist in records():
        hit = score(terms, title, path.rsplit('/', 1)[-1], PARKS[park])
        if hit:
            ranked.append((-hit, title, path, park, page, recordist))
    out = []
    for _, title, path, park, page, recordist in sorted(ranked)[:limit]:
        creator = 'National Park Service' + (f' ({recordist})' if recordist else '')
        out.append(asset('nps', path.rsplit('/', 1)[-1][:-4], f'{title}, {PARKS[park]}', creator, PAGE % (park, page),
                         [variant(BASE + path, 'mp3')], PDM, category,
                         ['Public domain according to the park sound library; credit "National Park Service".',
                          'Field recording: it may contain wind, other animals or voices; listen before using.']))
    return out
