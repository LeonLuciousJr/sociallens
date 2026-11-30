# SocialLens API Contract

## POST /api/auth/register
Request: { email: string, displayName: string, password: string }
Success: 201 { user: User, accessToken: string, refreshToken: string }
Errors:
    400 EMAIL_ALREADY_REGISTERED — "This email is already registered."
    400 WEAK_PASSWORD — "Password does not meet strength requirements."

## POST /api/auth/login
Request: { email: string, password: string }
Success: 200 { user: User, accessToken: string, refreshToken: string }
Errors:
    401 INVALID_CREDENTIALS — "Invalid email or password."

## GET /api/posts?page=n&onlyFollowing=b&liked=b
Auth: optional. `onlyFollowing` and `liked` apply only to authenticated requests; anonymous
requests get the public feed.
Success: 200 { count: number, next: string | null, previous: string | null, results: Post[] }
(DRF page-number pagination, 20 posts per page.)

Post: { id, authorId, title, body, mediaType, caption, media, media_url, likes, likedByMe, followingAuthor, created_at }
- `likes`: array of Like ids; its length is the like count.
- `likedByMe`: true when the authenticated viewer has liked this post. Always false for anonymous requests.
- `followingAuthor`: true when the authenticated viewer follows `authorId`. Always false for anonymous requests.
  Clients use these two flags to choose the Like/Unlike and Follow/Unfollow labels.

## POST /api/media
Request: { file: imageFile, mediaType: string }
Success: 201 { mediaId: string, url: string }
Errors:
    400 MEDIA_REQUIRED — "A media file is required."
    400 INVALID_MEDIA_TYPE — "Media type must be an image."

## POST /api/posts
Request: { title: string, body: string, mediaType: string, media: string, caption: string}
Success: 201 { post: Post }
Errors:
    422 TITLE_REQUIRED — "Title must not be blank."
    422 BODY_OR_MEDIA_REQUIRED — "Either body or media must be provided."
    422 INVALID_MEDIA — "Media is invalid or unsupported."
    401 UNAUTHENTICATED — "Authentication is required to post."

## Social actions
Like and follow each use one endpoint. The target ID travels in the JSON body, not in the path or a fragment.
`DELETE` removes the relationship. The old `/api/unlike` and `/api/unfollow` routes are removed and return 404.

Both methods require a Bearer token. A request without a valid token returns 401.

Idempotency: repeating `POST` or `DELETE` is safe. `POST` creates the relationship once; a repeat
returns 200 with `created: false`. `DELETE` returns 204 whether or not the relationship existed.

## POST /api/like
Request: { postId: string }
Success: 201 { liked: true, created: true } when the like is new
         200 { liked: true, created: false } when the post was already liked

## DELETE /api/like
Request: { postId: string }
Success: 204 No Content (also when the post was not liked)

## POST /api/follow
Request: { authorId: string }
Success: 201 { followed: true, created: true } when the follow is new
         200 { followed: true, created: false } when already following

## DELETE /api/follow
Request: { authorId: string }
Success: 204 No Content (also when not following)
