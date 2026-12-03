import sys, json
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

img = mpimg.imread(sys.argv[1])
h, w = img.shape[:2]
plt.imshow(img)
plt.title("Left-click polygon corners, press Enter when finished")
pts = plt.ginput(n=-1, timeout=0)
print(json.dumps([[round(x / w, 4), round(y / h, 4)] for x, y in pts]))
