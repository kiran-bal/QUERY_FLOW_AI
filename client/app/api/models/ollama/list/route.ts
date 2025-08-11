export const dynamic = 'force-dynamic'

export async function GET() {
  const server = process.env.NEXT_PUBLIC_SERVER_URL || 'http://localhost:8000'
  const resp = await fetch(`${server}/api/models/ollama/list`, { cache: 'no-store' })
  const data = await resp.json()
  return Response.json(data)
}
