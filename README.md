# EasyNavLog Instagram auto-poster

Posts approved items in `queue.json` at their scheduled time. Free: Instagram's API plus GitHub Actions.

## Setup

1. The repo must stay **public** so Instagram can fetch the images.
2. Meta app "EasyNavLog Poster" (business portfolio Easynavlog LLC), Instagram API with Unified Login,
   configuration "Posting only" (instagram_basic, instagram_content_publish). @easynavlog is an Instagram Tester.
3. Generate the token there and save it as the repo secret `IG_TOKEN`. It is a system-user token that does not
   expire. Never commit it to a file.
4. Put the Instagram account ID in `ig_id.txt`.
5. Actions tab > Check setup > Run workflow. A green check means it works.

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
- Only `"approved": true` items post. One per hourly run. More than 36 hours late is marked `missed`, not posted.
- Times can drift some minutes because GitHub's scheduler is not exact.

## Limits

- Reels need their audio already in the file. Instagram's music library is not available to the API.
- Stories are not covered (the API only allows them for Business accounts).
- GitHub pauses schedules on a public repo after 60 days with no commits. Regular batches prevent that.
