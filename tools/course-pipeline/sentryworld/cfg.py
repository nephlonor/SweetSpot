# SentryWorld, Stevens Point (Wisconsin; Robert Trent Jones Jr., 1982, rebuilt by him in 2013-15): origin and the 1 m grid (metres east/north of the origin)
LAT0, LON0 = 44.5446, -89.5593
E0, N0, W, H = -1000, -600, 2000, 1200
PROJ = 'USGS_LPC_WI_Portage_2016'
NAME = 'SentryWorld'; KEY = 'sentryworld'
# scorecard: yards from the Black, Blue and White tees, GolfPass (holes add up to 3,544 + 3,558 = 7,102, 3,249 + 3,294 = 6,543, 2,974 + 2,987 = 5,961; its tee table
# gives 7,145 for the Black, from another version of the card); par and men's stroke index from the same card (par matches OSM)
CARD = {1: (4, 7, 459, 423, 385), 2: (4, 5, 496, 475, 441), 3: (3, 17, 185, 149, 130), 4: (4, 13, 348, 328, 299), 5: (5, 1, 492, 467, 425), 6: (4, 9, 484, 406, 376), 7: (3, 15, 221, 206, 168), 8: (4, 11, 385, 339, 326), 9: (5, 3, 474, 456, 424),
        10: (5, 4, 611, 566, 524), 11: (4, 14, 321, 293, 259), 12: (3, 18, 180, 165, 139), 13: (4, 12, 419, 419, 335), 14: (5, 2, 572, 516, 484), 15: (4, 10, 457, 424, 383), 16: (3, 16, 200, 168, 143), 17: (4, 8, 362, 331, 321), 18: (4, 6, 436, 412, 399)}
TEE_NAMES = ['Black', 'Blue', 'White']
# tees placed by hand (prep.py keeps them): the 1st plays from the round back box by the clubhouse (OSM's own tee; the nearest-to-the-card search took
# the 17th's forward box 100 m away, by the 16th's flower beds)
TEE_BOX = {1: (-360.6, -9.5)}
