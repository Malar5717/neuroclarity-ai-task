# Asymmetry Detection in Mostly Symmetric Images


## Approach
- The image is mirrored horizontally and compared with its symmetric counterpart.
- An asymmetry map is computed using normalized intensity difference.
- Only **positive** asymmetry responses are used for masking, since the actual anomaly appears **brighter** while the mirrored counterpart becomes negative.
- The asymmetric blobs are detected, and the strongest region is selected.

## Thresholding
- A sensitive MAD-based threshold was used since missing a real anomaly is more risky than detecting a few extra noisy regions.
- MAD (Median Absolute Deviation) measures the typical variation from the median and is more robust to extreme outliers than mean/std-based methods.

## Noise Handling
- Instead of smoothing the image directly, small disconnected blobs are filtered after thresholding. This preserves sharp boundaries while still removing tiny noisy detections

## Error Handling
- When both mirrored pixels are completely black, the denominator becomes zero, so asymmetry is computed only for valid non-zero regions to avoid division-by-zero errors.


## Output

<p>
	<img src="input.jpeg" alt="Input" width="240" style="margin-right:12px;"/>
	<img src="output.png" alt="Output" width="240"/>
</p>

### How to Run
```py
pip install -r requirements.txt
python detect.py
```
