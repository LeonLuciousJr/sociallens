import { afterEach, expect, test, vi } from 'vitest'
import { apiUrl, mediaUrl } from '../src/deployment.js'
import { request } from '../src/api.js'
import { safeMediaUrl } from '../src/contract.js'

afterEach(() => { vi.unstubAllEnvs(); vi.unstubAllGlobals() })

test('local requests and media preserve the Vite proxy paths', () => {
  vi.stubEnv('VITE_API_ORIGIN', '')
  expect(apiUrl('/api/posts')).toBe('/api/posts')
  expect(mediaUrl('/uploads/image.png')).toBe('/uploads/image.png')
})

test('production requests preserve Bearer headers and route through the backend origin', async () => {
  vi.stubEnv('VITE_API_ORIGIN', 'https://api.example.com/')
  const fetch = vi.fn().mockResolvedValue(new Response('{"ok":true}'))
  vi.stubGlobal('fetch', fetch)
  await request('/api/posts', { headers: { Authorization: 'Bearer test' } })
  expect(fetch).toHaveBeenCalledWith('https://api.example.com/api/posts', expect.objectContaining({
    headers: expect.objectContaining({ Authorization: 'Bearer test' }), credentials: 'omit',
  }))
})

test('relative media uses the backend while absolute Supabase media remains unchanged', () => {
  vi.stubEnv('VITE_API_ORIGIN', 'https://api.example.com')
  expect(safeMediaUrl('/uploads/a.png')).toBe('https://api.example.com/uploads/a.png')
  expect(safeMediaUrl('uploads/a.png')).toBe('https://api.example.com/uploads/a.png')
  const url = 'https://project.supabase.co/storage/v1/object/public/media/a.png'
  expect(safeMediaUrl(url)).toBe(url)
  expect(safeMediaUrl('javascript:alert(1)')).toBeNull()
})

test.each(['ftp://host', 'https://user:password@host', 'https://host/api', 'https://host?q=1', 'https://host/#fragment'])('rejects invalid API origin %s', (origin) => {
  vi.stubEnv('VITE_API_ORIGIN', origin)
  expect(() => apiUrl('/api/posts')).toThrow()
})

test('rejects arbitrary request destinations', () => {
  expect(() => apiUrl('https://other.example/api/posts')).toThrow()
})
