import { useEffect, useRef, useState } from 'react'
import { interactionAvailable, setInteraction } from '../api.js'
import Notice from './Notice.jsx'

const PENDING_LABEL = 'Updating…'

export default function PostCard({ post, session, onChanged, onExpired }) {
  const [pending, setPending] = useState('')
  const [error, setError] = useState('')
  const [imageFailed, setImageFailed] = useState(false)
  const activeRequest = useRef(null)
  useEffect(() => () => activeRequest.current?.abort(), [])
  const date = new Date(post.createdAt)
  const ownPost = session?.user?.id === post.authorId

  // enable=true creates the relationship and enable=false removes it. Both are idempotent on the server.
  async function toggle(kind, enable) {
    if (activeRequest.current) return
    const controller = new AbortController()
    activeRequest.current = controller
    setPending(kind)
    setError('')
    try {
      await setInteraction(kind, kind === 'like' ? post.id : post.authorId, enable, session, controller.signal)
      if (!controller.signal.aborted) onChanged()
    } catch (failure) {
      if (!controller.signal.aborted) {
        setError(failure.message)
        if (failure.status === 401) onExpired()
      }
    } finally {
      if (!controller.signal.aborted) setPending('')
      activeRequest.current = null
    }
  }

  // One control per relationship. Its label names the action it will perform next.
  // Every label is rendered in a hidden sizer stacked in the same grid cell, so the
  // button is always as wide as its widest label and does not move when the label changes.
  function toggleButton(kind, active, activeLabel, inactiveLabel) {
    const available = interactionAvailable(kind)
    const label = active ? activeLabel : inactiveLabel
    return (
      <button
        type="button"
        className="interaction-button interaction-toggle"
        disabled={Boolean(pending) || !available}
        title={available ? undefined : 'This action is not available yet.'}
        onClick={() => toggle(kind, !active)}
      >
        <span className="toggle-sizer" aria-hidden="true">
          {[inactiveLabel, activeLabel, PENDING_LABEL].map((text) => <span key={text}>{text}</span>)}
        </span>
        <span className="toggle-label">{pending === kind ? PENDING_LABEL : label}</span>
      </button>
    )
  }

  return (
    <article className="post-card">
      <div className="post-label"><span className="post-marker" aria-hidden="true" /><span>{ownPost ? 'You' : `Author ${post.authorId}`}</span>{!Number.isNaN(date.getTime()) && <time dateTime={post.createdAt}>{date.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' })}</time>}</div>
      <h2>{post.title}</h2>
      {post.mediaType === 'TEXT' ? <p className="post-body">{post.body}</p> : <figure className="post-image">{post.imageUrl && !imageFailed ? <img src={post.imageUrl} alt={post.caption || post.title} loading="lazy" onError={() => setImageFailed(true)} /> : <p className="muted">This image could not be displayed.</p>}{post.body && <p className="post-body">{post.body}</p>}{post.caption && <figcaption>{post.caption}</figcaption>}</figure>}
      <div className="post-actions"><span className="like-count">{post.likes} {post.likes === 1 ? 'like' : 'likes'}</span>{session && <>
        {toggleButton('like', post.likedByMe, 'Unlike', 'Like')}
        {!ownPost && toggleButton('follow', post.followingAuthor, 'Unfollow', 'Follow')}
      </>}</div>
      {error && <Notice error>{error}</Notice>}
    </article>
  )
}
