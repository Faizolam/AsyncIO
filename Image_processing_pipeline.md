Image processing pipeline (with parallel and sequential parts) – Help wanted to check thinking

https://community.temporal.io/t/use-case-image-processing-pipeline-with-parallel-and-sequential-parts-help-wanted-to-check-thinking/7499



Yes, Lorem Picsum (picsum.photos) fully supports direct ID-to-URL mapping. [publicapis](https://publicapis.io/lorem-picsum-api)

Use the format `https://picsum.photos/id/{image_id}/{width}/{height}`—for example, ID 237 becomes `https://picsum.photos/id/237/800/600`. [picsum](https://picsum.photos)

You can get a full list of available image IDs via their API at `https://picsum.photos/v2/list?limit=100`, then map your ID array to these URLs for concurrent fetching. [write.corbpie](https://write.corbpie.com/lorem-picsum-placeholder-images-as-you-want-them/)

---

Lorem Picsum has over 1,000 fixed images in its collection, indexed from 0 up to at least 1,066 (and possibly more as new ones are occasionally added). [picsum](https://picsum.photos)

The `/v2/list` endpoint doesn't specify a hard max limit per request, but it defaults to 30 items and supports `?limit=100` (or higher like 1000 in tests)—use pagination with `?page=N` to fetch all. [stackoverflow](https://stackoverflow.com/questions/75302350/how-to-use-the-second-input-that-sets-the-limit-for-displayed-images-on-the-fetc)

For concurrent practice, grab IDs from a full list request (e.g., loop pages), then map to URLs like `/id/237/800/600`. [picsum](https://picsum.photos)

---

Yes, Picsum's `/v2/list` endpoint uses `?page=N` for pagination and `?limit=M` to control items per page (default 30, up to at least 100). [picsum](https://picsum.photos)

**How to Fetch All Images**

Start with `https://picsum.photos/v2/list?page=1&limit=100` to get the first 100 IDs as JSON. [knowledge.xaselgio](https://knowledge.xaselgio.net/assets/53/read)

Check the `Link` HTTP header in responses for `rel="next"` (e.g., `<https://picsum.photos/v2/list?page=2&limit=100>; rel="next"`) to detect more pages—loop fetches until no "next" link appears. [lorem-picsum.netlify](https://lorem-picsum.netlify.app)

**Code Example (JavaScript)**

```javascript
async function fetchAllIds() {
  let allIds = [];
  let page = 1;
  while (true) {
    const res = await fetch(`https://picsum.photos/v2/list?page=${page}&limit=100`);
    const ids = await res.json();
    if (ids.length === 0) break;
    allIds.push(...ids.map(img => img.id));
    const link = res.headers.get('Link');
    if (!link?.includes('rel="next"')) break;
    page++;
  }
  return allIds; // ~1000+ IDs total
}
```

This collects all IDs (over 1,000 total), then map to image URLs like `/id/${id}/800/600` for concurrent fetches. [github](https://github.com/DMarby/picsum-photos/issues/17)


---

The Open Images Dataset index at https://storage.googleapis.com/openimages/web/index.html provides CSV files listing ~9 million image IDs with direct thumbnail URLs (e.g., `https://storage.googleapis.com/openimages/2018_04/train/images/0002/000060e3121c7305.jpg`). [storage.googleapis](https://storage.googleapis.com/openimages/web/index.html)

**Fetch Process**

Download the `train-images.csv` (or validation/test equivalents) from the download page—it contains columns like `ImageID` and `Thumbnail300KURL` for direct GCS links. [storage.googleapis](https://storage.googleapis.com/openimages/web/download_v7.html)

Map your list of ImageIDs to full URLs: `https://storage.googleapis.com/openimages/2018_04/{split}/images/{prefix}/{ImageID}.jpg`, then fetch concurrently via Promise.all() or similar (CORS-enabled). [tensorflow](https://www.tensorflow.org/datasets/catalog/open_images_v4)

**Example Code (JavaScript)**
```javascript
const imageIds = ['000060e3121c7305', '000002b66c9c498e']; // from CSV
const split = 'train';
const urls = imageIds.map(id => 
  `https://storage.googleapis.com/openimages/2018_04/${split}/images/${id.slice(0,4)}/${id}.jpg`
);

const images = await Promise.all(urls.map(url => fetch(url).then(r => r.blob())));
```
This supports batched concurrent requests perfectly for practice. [github](https://github.com/openimages/dataset/blob/master/READMEV3.md)