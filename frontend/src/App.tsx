import { Routes, Route, Navigate } from 'react-router-dom'
import { ConfigProvider } from 'antd'
import zhCN from 'antd/locale/zh_CN'
import MainLayout from './components/Layout/MainLayout'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import TicketList from './pages/Tickets/TicketList'
import TicketDetail from './pages/Tickets/TicketDetail'
import TicketCreate from './pages/Tickets/TicketCreate'
import FAQList from './pages/FAQ/FAQList'
import TeamList from './pages/Teams/TeamList'
import UserList from './pages/Users/UserList'
import AgentDemo from './pages/Agent/AgentDemo'
import { useAuthStore } from './store/auth'

const PrivateRoute = ({ children }: { children: React.ReactNode }) => {
  const { isAuthenticated } = useAuthStore()
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" replace />
}

function App() {
  return (
    <ConfigProvider
      locale={zhCN}
      theme={{
        token: {
          colorPrimary: '#1898ff',
          borderRadius: 8,
          fontFamily: "'PingFang SC', 'Microsoft YaHei', sans-serif",
        },
      }}
    >
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/*"
          element={
            <PrivateRoute>
              <MainLayout>
                <Routes>
                  <Route path="/" element={<Dashboard />} />
                  <Route path="/tickets" element={<TicketList />} />
                  <Route path="/tickets/create" element={<TicketCreate />} />
                  <Route path="/tickets/:id" element={<TicketDetail />} />
                  <Route path="/faq" element={<FAQList />} />
                  <Route path="/teams" element={<TeamList />} />
                  <Route path="/users" element={<UserList />} />
                  <Route path="/agent" element={<AgentDemo />} />
                </Routes>
              </MainLayout>
            </PrivateRoute>
          }
        />
      </Routes>
    </ConfigProvider>
  )
}

export default App
