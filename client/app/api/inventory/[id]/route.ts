export const dynamic = 'force-dynamic'

export async function GET(request: Request, { params }: { params: { id: string } }) {
  const server = process.env.NEXT_PUBLIC_SERVER_URL || 'http://localhost:8000'
  const resp = await fetch(`${server}/api/inventory/${params.id}`, { cache: 'no-store' })
  const data = await resp.json()
  return Response.json(data)
}

export async function PUT(request: Request, { params }: { params: { id: string } }) {
  const server = process.env.NEXT_PUBLIC_SERVER_URL || 'http://localhost:8000'
  const body = await request.json()
  const resp = await fetch(`${server}/api/inventory/${params.id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
  })
  const data = await resp.json()
  return Response.json(data)
}

export async function DELETE(request: Request, { params }: { params: { id: string } }) {
  const server = process.env.NEXT_PUBLIC_SERVER_URL || 'http://localhost:8000'
  const resp = await fetch(`${server}/api/inventory/${params.id}`, {
    method: 'DELETE'
  })
  const data = await resp.json()
  return Response.json(data)
}
