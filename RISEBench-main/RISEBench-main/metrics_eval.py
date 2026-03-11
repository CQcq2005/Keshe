import os
import os.path as osp
import argparse
import json
import pandas as pd
from skimage.io import imread
from skimage.metrics import peak_signal_noise_ratio as psnr
from skimage.metrics import structural_similarity as ssim

from skimage.transform import resize
import numpy as np

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=str, default='data/data_total.json', help='Json Path')
    parser.add_argument('--output', type=str, required=True, help='Output dir outputs/MODEL_NAME')
    parser.add_argument('--input', type=str, default='data', help='Input Image Dir')
    args = parser.parse_args()

    data = json.load(open(args.data, 'r', encoding='utf-8'))
    df = pd.DataFrame(data)

    rows = []
    for _, item in df.iterrows():
        idx = item['index']
        cat = item['category']
        ref_img = item.get('reference_img', None)
        if ref_img is None or (hasattr(pd, 'isna') and pd.isna(ref_img)):
            continue
        
        # Search for generated image
        pred_path = None
        idx_num = idx.split('_')[-1] # e.g. temporal_reasoning_1 -> 1
        
        # Priority 1: User structure <cat>_images/<idx_num>.<ext> or <idx>.<ext>
        # Priority 2: Standard structure images/<cat>/<idx>.<ext>
        
        candidates = []
        for suf in ['png', 'jpg', 'jpeg', 'webp']:
            # User structure 1: <output>/<cat>_images/<idx>.<ext>
            candidates.append(osp.join(args.output, f'{cat}_images', f"{idx}.{suf}"))
            # User structure 2: <output>/<cat>_images/<idx_num>.<ext>
            candidates.append(osp.join(args.output, f'{cat}_images', f"{idx_num}.{suf}"))
            # Standard structure: <output>/images/<cat>/<idx>.<ext>
            candidates.append(osp.join(args.output, 'images', cat, f"{idx}.{suf}"))
            
        for p in candidates:
            if osp.exists(p):
                pred_path = p
                break
                
        if pred_path is None:
            # print(f"Missing pred for {idx}")
            continue
            
        gt_path = osp.join(args.input, ref_img)
        if not osp.exists(gt_path):
            print(f"Missing GT for {idx}: {gt_path}")
            continue

        try:
            img_pred = imread(pred_path)
            img_gt = imread(gt_path)
            
            # Handle RGBA vs RGB
            if img_pred.ndim == 3 and img_pred.shape[2] == 4:
                img_pred = img_pred[:,:,:3]
            if img_gt.ndim == 3 and img_gt.shape[2] == 4:
                img_gt = img_gt[:,:,:3]
                
            # Resize pred to match GT
            if img_pred.shape != img_gt.shape:
                img_pred = resize(img_pred, img_gt.shape, preserve_range=True, anti_aliasing=True).astype(img_gt.dtype)
                
            rows.append(dict(index=idx, category=cat,
                             PSNR=float(psnr(img_gt, img_pred, data_range=img_gt.max()-img_gt.min() if img_gt.max()!=img_gt.min() else 255)),
                             SSIM=float(ssim(img_gt, img_pred, channel_axis=-1 if img_gt.ndim==3 else None))))
        except Exception as e:
            print(f"Error calculating metrics for {idx}: {e}")
            rows.append(dict(index=idx, category=cat, PSNR=None, SSIM=None))

    res_df = pd.DataFrame(rows)
    out_csv = osp.join(args.output, f"{osp.basename(args.output)}_metrics.csv")
    res_df.to_csv(out_csv, index=False)
    if len(res_df):
        print(f"Saved {len(res_df)} metric rows to {out_csv}")
        print(f"Mean PSNR: {res_df['PSNR'].dropna().mean() if 'PSNR' in res_df else 'N/A'}")
        print(f"Mean SSIM: {res_df['SSIM'].dropna().mean() if 'SSIM' in res_df else 'N/A'}")
    else:
        print("No reference_img samples found for metrics.")

if __name__ == '__main__':
    main()
