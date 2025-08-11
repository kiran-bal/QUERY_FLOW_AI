import Chat from '@/components/Chat'
import ProtectedRoute from '@/components/ProtectedRoute'

export default function ChatPage() {
  return (
    <ProtectedRoute>
      <Chat />
    </ProtectedRoute>
  )
}



