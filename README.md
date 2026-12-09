# EasyNavLog Instagram auto-poster

Posts approved items in `queue.json` at their scheduled time. Free: Instagram's API plus GitHub Actions.

## One-time setup (about 30 minutes)

1. The repo must stay **public** so Instagram can fetch the images.
2. developers.facebook.com: create an app with the Instagram use case. Add @easynavlog as an Instagram tester,
   accept the invite in Instagram, then generate an access token with the basic and content publish permissions.
3. Repo > Settings > Secrets and variables > Actions: add `IG_TOKEN` (the token from step 2).
4. GitHub > Settings > Developer settings > Fine-grained tokens: make one limited to this repo with
   "Secrets: read and write". Add it as the secret `SECRETS_PAT`. It lets the token renew itself.
   Note its expiry date; GitHub will email you before it lapses.
5. Actions tab > Check setup > Run workflow. A green check means both secrets work.
   (Token renewal cannot be tested until the Instagram token is 24 hours old.)

Never commit either token to a file.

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
