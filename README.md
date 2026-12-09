# EasyNavLog auto-poster (Instagram and Facebook)

Posts approved items in `queue.json` to @easynavlog and the Easynavlog Facebook Page at their scheduled time.
Free: Meta's API plus GitHub Actions.

## Setup

1. The repo must stay **public** so Meta can fetch the images.
2. Meta app "EasyNavLog Poster" (business portfolio Easynavlog LLC), configuration "Posting IG and FB"
   (instagram_basic, instagram_content_publish, pages_show_list, pages_read_engagement, pages_manage_posts).
3. The app must be switched to Live, or Facebook posts are not visible to the public.
4. Save a system-user token that can reach both accounts as the repo secret `IG_TOKEN`. Never commit it to a file.
5. IDs (not secret) are in `ig_id.txt` and `fb_page_id.txt`.
6. Actions tab > Check setup > Run workflow. A green check means both accounts work.

## Queue format

```json
[
  {
    "id": "2027-01-05-hero",
    "publish_at": "2027-01-05T19:30:00-05:00",
    "files": ["hero.jpg"],
    "caption": "Caption text",
    "approved": true
  }
]
```

- Images must be JPEG, in `media/`. Several images make a carousel. An .mp4 posts as a Reel.
- Only `"approved": true` items post. One per hourly run.
- `done` records which platforms have the post. If one fails, only that one is retried the next hour. More than 36 hours late is marked `missed`, not posted.
- Times can drift some minutes because GitHub's scheduler is not exact.

## Limits

- Reels need their audio already in the file. Instagram's music library is not available to the API.
- Stories are not covered (the API only allows them for Business accounts).
- GitHub pauses schedules on a public repo after 60 days with no commits. Regular batches prevent that.
