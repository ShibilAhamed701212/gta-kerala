import cv2, numpy as np, json, sys

for i, (c, id, ref) in enumerate(
    zip(
        json.load(open("cameras.json")),
        json.load(open("site.json"))["photographs"],
        sys.argv[1:],
    )
):
    a = cv2.imread("/tmp/view%d.png" % i)
    f, k1, k2 = c["lens"]
    p = np.indices((908, 1211), dtype="f")[::-1].transpose(1, 2, 0)
    mid = np.array([605, 453.5])
    d = (p - mid) / (1211 * f)
    q = d
    for _ in range(6):
        r = (q * q).sum(axis=-1, keepdims=True)
        q = d / (1 + k1 * r + k2 * r * r)
    b = cv2.remap(
        a,
        (mid + q * 1211 * f).astype("f"),
        None,
        cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )
    cv2.imwrite(id + ".jpg", np.hstack((cv2.imread(ref), b)), [1, 94])
