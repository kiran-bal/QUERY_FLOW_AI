export async function DELETE(_: Request, { params }: { params: { id: string } }) {
  const server = process.env.NEXT_PUBLIC_SERVER_URL || 'http://localhost:8000'
  const resp = await fetch(`${server}/api/sources/${params.id}`, { method: 'DELETE' })
  const data = await resp.json()
  return Response.json(data)
}



