# Second-source check: all 74 stops against satellite images

**Done by:** the project team with an AI assistant, on screen, on 2026-12-26. **Not a site visit.**
**Second source:** Esri World Imagery around each stop (`tools/imagery_check.py`): about 0.3 m per pixel where available, otherwise about 0.6 m per pixel. Image dates are not shown by the service and may be several years old. Images are not included in the project. Anyone can recheck by opening the coordinates in any satellite map.

**What we looked for:** zebra marks across the ECR, footbridges or underpasses within about 200 m of the stop.
**Results allowed:** "crossing visible", "none visible", "unclear" (haze, trees, dense traffic, or road works). We did not guess: if we could not see the road surface clearly, we wrote "unclear".
**Rounds:** the first 10 stops were checked first ("first 10"); the other 64 later the same day ("second round"). Stops within about 120 m of each other share one image ("image group").

## How often the map was wrong

| Stops with no mapped crossing within 300 m | Stops |
|---|---|
| Crossing visible (map missed it) | 36 |
| None visible (map and image agree) | 14 |
| Unclear | 21 |
| **Total** | **71** |

Of the 50 stops with a clear image, the map missed a visible crossing at **36 (72%)**. All 3 stops with a mapped crossing within 300 m had a crossing visible: the map showed no false crossings.

Zebra marks do not prove a crossing is safe. On a divided road at 80 km/h a painted crossing does not by itself give a person a gap. That is what the gap counter measures.

## Corrected ranking

The stop finder now ranks: (1) no mapped crossing within 300 m and **none visible**; (2) no mapped crossing within 300 m and **unclear**; (3) crossing visible or mapped. Inside each group the map rank is kept. The map rank is shown beside the corrected rank on the page and in `results/stops_ranked.csv`.

## All stops

| Rank | Map rank | Stop (name in map) | OSM node | Map says | Image result | What we saw | Checked | Round |
|---|---|---|---|---|---|---|---|---|
| 1 | 9 | (no name in map) | 2154131506 | no mapped crossing within 2 km | none visible | road clearly visible; no zebra marks within about 180 m | 2026-12-26 | second round |
| 2 | 15 | Injambakkam | 3247419936 | no mapped crossing within 2 km | none visible | no zebra marks seen within about 200 m | 2026-12-26 | first 10 |
| 3 | 16 | Saibaba | 3247421162 | no mapped crossing within 2 km | none visible | no zebra marks seen within about 180 m | 2026-12-26 | second round |
| 4 | 18 | Injambakkam | 3247422104 | no mapped crossing within 2 km | none visible | road clearly visible; no zebra marks within about 180 m | 2026-12-26 | second round |
| 5 | 19 | Nainar Depot | 3258047153 | no mapped crossing within 2 km | none visible | road clearly visible; no zebra marks within about 180 m | 2026-12-26 | second round |
| 6 | 26 | Pattipulam Kaavamaram | 3259612618 | no mapped crossing within 2 km | none visible | no zebra marks seen within about 200 m | 2026-12-26 | first 10 |
| 7 | 28 | Nemmili Saibaba | 3259625476 | no mapped crossing within 2 km | none visible | road clearly visible; no zebra marks within about 180 m | 2026-12-26 | second round |
| 8 | 31 | Nemmili Saibaba | 3259632242 | no mapped crossing within 2 km | none visible | road clearly visible; no zebra marks within about 180 m | 2026-12-26 | second round |
| 9 | 33 | Ilanthoppu | 3259654159 | no mapped crossing within 2 km | none visible | road clearly visible; no zebra marks within about 180 m | 2026-12-26 | second round |
| 10 | 35 | Ilanthoppu | 3261248252 | no mapped crossing within 2 km | none visible | road clearly visible; no zebra marks within about 180 m | 2026-12-26 | second round |
| 11 | 36 | Nemmili Saibaba | 3261249518 | no mapped crossing within 2 km | none visible | road clearly visible; no zebra marks within about 180 m | 2026-12-26 | second round |
| 12 | 37 | Pattipulam Kaavamaram | 3261249563 | no mapped crossing within 2 km | none visible | road clearly visible; no zebra marks within about 180 m | 2026-12-26 | second round |
| 13 | 41 | Nainar Depot | 3261261651 | no mapped crossing within 2 km | none visible | road clearly visible; no zebra marks within about 180 m | 2026-12-26 | second round |
| 14 | 43 | Saibaba | 3262960162 | no mapped crossing within 2 km | none visible | no zebra marks seen within about 180 m | 2026-12-26 | second round |
| 15 | 1 | Sulerikadu | 3259616908 | no mapped crossing within 2 km | unclear | possible zebra marks at side-road junction about 70 m north | 2026-12-26 | first 10 |
| 16 | 2 | Sulerikadu | 3261250561 | no mapped crossing within 2 km | unclear | hazy image; possible zebra marks about 25 m south and 60 m north, cannot confirm | 2026-12-26 | second round |
| 17 | 3 | Kottivakkam | 1457114934 | no mapped crossing within 2 km | unclear | dense traffic covers the road; no marks can be confirmed | 2026-12-26 | second round |
| 18 | 4 | Kottivakkam | 3247388390 | no mapped crossing within 2 km | unclear | dense traffic covers the road; no marks can be confirmed | 2026-12-26 | second round |
| 19 | 7 | Arsasi Mandi | 1453592060 | no mapped crossing within 2 km | unclear | busy junction, traffic covers the road | 2026-12-26 | second round |
| 20 | 8 | Kottivakkam | 1457114942 | no mapped crossing within 2 km | unclear | dense traffic covers the road; no marks can be confirmed | 2026-12-26 | second round |
| 21 | 10 | Mammallapuram Byepass | 2376337518 | no mapped crossing within 2 km | unclear | road works at the bypass junction; layout changing | 2026-12-26 | second round |
| 22 | 11 | Thiruvanmiyur RTO | 3247310920 | no mapped crossing within 2 km | unclear | road hidden by trees; cannot tell | 2026-12-26 | first 10 |
| 23 | 12 | Kotivakkam | 3247394198 | no mapped crossing within 2 km | unclear | dense traffic covers the road; no marks can be confirmed | 2026-12-26 | second round |
| 24 | 13 | Chinna Neelankarai | 3247406935 | no mapped crossing within 2 km | unclear | dense traffic covers the road | 2026-12-26 | second round |
| 25 | 14 | Vettuvankeni | 3247410861 | no mapped crossing within 2 km | unclear | dense traffic covers the road | 2026-12-26 | second round |
| 26 | 17 | Neelankarai | 3247421163 | no mapped crossing within 2 km | unclear | dense traffic covers the road | 2026-12-26 | second round |
| 27 | 34 | Mammallapuram Byepass | 3259658174 | no mapped crossing within 2 km | unclear | road works at the bypass junction; layout changing | 2026-12-26 | second round |
| 28 | 44 | Chinna Neelankarai | 3262970161 | no mapped crossing within 2 km | unclear | dense traffic covers the road | 2026-12-26 | second round |
| 29 | 47 | Buhari Hotel Bus Stop | 5332423915 | no mapped crossing within 2 km | unclear | dense traffic covers the road | 2026-12-26 | second round |
| 30 | 48 | Thiruvanmiyur RTO | 5332440110 | no mapped crossing within 2 km | unclear | trees and traffic hide the road | 2026-12-26 | second round |
| 31 | 54 | Bus to Pondicherry | 11601577569 | no mapped crossing within 2 km | unclear | road works at the bypass junction; layout changing | 2026-12-26 | second round |
| 32 | 56 | Panaiyur | 7170102954 | nearest mapped crossing 1964 m | unclear | possible faint marks about 125 m south; cannot confirm | 2026-12-26 | second round |
| 33 | 57 | VGP | 3261262339 | nearest mapped crossing 1809 m | unclear | dense traffic covers the road | 2026-12-26 | second round |
| 34 | 58 | VGP | 3258044670 | nearest mapped crossing 1801 m | unclear | dense traffic covers the road | 2026-12-26 | second round |
| 35 | 67 | (no name in map) | 3258047142 | nearest mapped crossing 770 m | unclear | busy junction, traffic covers the road | 2026-12-26 | second round |
| 36 | 5 | Pallavakkam | 3262998692 | no mapped crossing within 2 km | crossing visible | zebra marks about 50 m north at a side-road junction | 2026-12-26 | second round |
| 37 | 6 | Muttukaadu | 368390910 | no mapped crossing within 2 km | crossing visible | zebra marks at side-road junction about 40 m north | 2026-12-26 | first 10 |
| 38 | 20 | Uthandi | 3258049393 | no mapped crossing within 2 km | crossing visible | zebra marks about 50 m north of rank 20 and about 30 m from rank 42 | 2026-12-26 | second round |
| 39 | 21 | MGM | 3258059445 | no mapped crossing within 2 km | crossing visible | zebra marks about 15 m north of the stop | 2026-12-26 | second round |
| 40 | 22 | Yellow Board | 3258069508 | no mapped crossing within 2 km | crossing visible | zebra marks about 90 m north | 2026-12-26 | second round |
| 41 | 23 | Boat House | 3259348351 | no mapped crossing within 2 km | crossing visible | zebra marks about 180 m north | 2026-12-26 | second round |
| 42 | 24 | Puthukalpakkam | 3259351985 | no mapped crossing within 2 km | crossing visible | zebra marks next to the stop | 2026-12-26 | second round |
| 43 | 25 | Periya Nemmili | 3259352014 | no mapped crossing within 2 km | crossing visible | zebra marks at the stop; shelters on both sides | 2026-12-26 | first 10 |
| 44 | 27 | Peroor | 3259616260 | no mapped crossing within 2 km | crossing visible | zebra marks at rank 27, about 80 m north of rank 38 | 2026-12-26 | second round |
| 45 | 29 | Krishnan Colony | 3259631204 | no mapped crossing within 2 km | crossing visible | zebra marks at the stop junction | 2026-12-26 | first 10 |
| 46 | 30 | Pattipulam Tea Kadai | 3259631242 | no mapped crossing within 2 km | crossing visible | zebra marks next to the stop | 2026-12-26 | second round |
| 47 | 32 | Pattipulam Colony | 3259640873 | no mapped crossing within 2 km | crossing visible | zebra marks about 50 m north | 2026-12-26 | second round |
| 48 | 38 | Peroor | 3261251123 | no mapped crossing within 2 km | crossing visible | zebra marks at rank 27, about 80 m north of rank 38 | 2026-12-26 | second round |
| 49 | 39 | Boat House | 3261253463 | no mapped crossing within 2 km | crossing visible | zebra marks about 180 m north | 2026-12-26 | second round |
| 50 | 40 | (no name in map) | 3261257466 | no mapped crossing within 2 km | crossing visible | zebra marks about 70 m south | 2026-12-26 | second round |
| 51 | 42 | Uthandi | 3261262160 | no mapped crossing within 2 km | crossing visible | zebra marks about 50 m north of rank 20 and about 30 m from rank 42 | 2026-12-26 | second round |
| 52 | 45 | (no name in map) | 3936181436 | no mapped crossing within 2 km | crossing visible | zebra marks about 55 m west at a junction | 2026-12-26 | second round |
| 53 | 46 | Muthalai Pannai | 3937174679 | no mapped crossing within 2 km | crossing visible | zebra marks at the stop | 2026-12-26 | second round |
| 54 | 49 | Muttukaadu | 5631301120 | no mapped crossing within 2 km | crossing visible | zebra marks about 40 m north at a side-road junction | 2026-12-26 | second round |
| 55 | 50 | Muthalai Pannai | 7169841061 | no mapped crossing within 2 km | crossing visible | zebra marks at the stop | 2026-12-26 | second round |
| 56 | 51 | Muttukaadu | 7170102888 | no mapped crossing within 2 km | crossing visible | zebra marks about 40 m north at a side-road junction | 2026-12-26 | second round |
| 57 | 52 | School for Physically Challenged | 7765336946 | no mapped crossing within 2 km | crossing visible | zebra marks at the stop | 2026-12-26 | second round |
| 58 | 53 | (no name in map) | 7765336956 | no mapped crossing within 2 km | crossing visible | zebra marks at the stop | 2026-12-26 | second round |
| 59 | 55 | (no name in map) | 14041561168 | no mapped crossing within 2 km | crossing visible | zebra marks about 50 m north of rank 20 and about 30 m from rank 42 | 2026-12-26 | second round |
| 60 | 59 | Muthukaadu | 3258058365 | nearest mapped crossing 1646 m | crossing visible | zebra marks about 20 m north | 2026-12-26 | second round |
| 61 | 60 | Ragas | 3261260258 | nearest mapped crossing 1518 m | crossing visible | zebra marks about 155 m north | 2026-12-26 | second round |
| 62 | 61 | Ragas | 3258057378 | nearest mapped crossing 1514 m | crossing visible | zebra marks about 155 m north | 2026-12-26 | second round |
| 63 | 62 | Water Tank | 3261264219 | nearest mapped crossing 1168 m | crossing visible | zebra marks next to both stops | 2026-12-26 | second round |
| 64 | 63 | Water Tank | 3258044158 | nearest mapped crossing 1073 m | crossing visible | zebra marks next to both stops | 2026-12-26 | second round |
| 65 | 64 | Semmancherikuppam | 3259348641 | nearest mapped crossing 882 m | crossing visible | zebra marks at junction about 150 m north-west | 2026-12-26 | first 10 |
| 66 | 65 | Therukupattu | 3259351069 | nearest mapped crossing 839 m | crossing visible | zebra marks about 30 m north | 2026-12-26 | second round |
| 67 | 66 | Therukupattu | 3261251961 | nearest mapped crossing 835 m | crossing visible | zebra marks about 30 m north | 2026-12-26 | second round |
| 68 | 68 | Chemmanchery Bus Stop | 3261251830 | nearest mapped crossing 685 m | crossing visible | zebra marks about 50 m south | 2026-12-26 | second round |
| 69 | 69 | Meera Nagar | 3261257465 | nearest mapped crossing 496 m | crossing visible | zebra marks at the stops | 2026-12-26 | second round |
| 70 | 70 | Meera Nagar | 3258057380 | nearest mapped crossing 492 m | crossing visible | zebra marks at the stops | 2026-12-26 | second round |
| 71 | 71 | Kanathur | 3258057379 | nearest mapped crossing 483 m | crossing visible | zebra marks about 10 m north | 2026-12-26 | second round |
| 72 | 72 | Thiruvidhanthai | 3261251802 | nearest mapped crossing 18 m | crossing visible | zebra marks about 45 m north and 55 m south | 2026-12-26 | first 10 |
| 73 | 73 | Thiruvidhanthai | 3259350322 | nearest mapped crossing 17 m | crossing visible | zebra marks about 45 m north and 55 m south | 2026-12-26 | second round |
| 74 | 74 | Kovalam Bye pass | 3259350074 | nearest mapped crossing 2 m | crossing visible | zebra marks next to the stop at signal junction | 2026-12-26 | first 10 |

## Other things we noticed

* **Lane count:** the map gives Sulerikadu 4 lanes in each direction. The image looks like 2 lanes each way. If the map is wrong, our crossing time for that stop is too high.
* **Road works:** at the Mamallapuram bypass junction the road layout was changing in the image.
* **Unclear city stops:** most "unclear" stops are in the busy city part, where traffic covers the road surface. A site visit is needed.

## Limits of this check

* One look, on screen, by the team with an AI assistant; not repeated by a second person.
* Image dates unknown; marks may have been added or worn away since.
* Distances are estimated by eye from the image scale.
* "None visible" does not prove the road has nowhere marked to cross; it means none was seen within about 200 m.
