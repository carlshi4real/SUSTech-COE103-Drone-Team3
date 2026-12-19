dep=52
rx=64.3
lower=2.65
upper=2.05
orient=True
volume=34.628435
mid=3.6
arm=1.75
def ribwidth(z):return lower if z<0 else upper
def width(z):return 2.8 if z==-dep else 2.77 if z==-69 else 2.05
