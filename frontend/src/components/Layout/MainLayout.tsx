import { useState, useEffect } from 'react'
import { Layout, Menu, Avatar, Dropdown, Badge, List, Spin, Empty } from 'antd'
import {
  DashboardOutlined,
  FileTextOutlined,
  QuestionCircleOutlined,
  TeamOutlined,
  UserOutlined,
  RobotOutlined,
  LogoutOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  BellOutlined,
  ExclamationCircleOutlined,
} from '@ant-design/icons'
import { useNavigate, useLocation } from 'react-router-dom'
import { useAuthStore } from '../../store/auth'
import { ticketApi } from '../../api'
import { useNotificationStore } from '../../store/notification'

const { Header, Sider, Content } = Layout

interface MainLayoutProps {
  children: React.ReactNode
}

const MainLayout = ({ children }: MainLayoutProps) => {
  const [collapsed, setCollapsed] = useState(true)  // 默认折叠侧边栏
  const [notifications, setNotifications] = useState<any[]>([])
  const [loadingNotifications, setLoadingNotifications] = useState(false)
  const navigate = useNavigate()
  const location = useLocation()
  const { user, logout } = useAuthStore()
  const { pendingCount, refreshCount } = useNotificationStore()

  // 加载未处理工单作为通知
  const loadNotifications = async () => {
    setLoadingNotifications(true)
    try {
      // 获取总数用于Badge显示，获取列表用于下拉菜单
      const response = await ticketApi.list({ page: 1, page_size: 5, status: 'pending' })
      setNotifications(response.data.items || [])
      refreshCount()  // 更新全局通知数量
    } catch (error) {
      console.error('加载通知失败', error)
    } finally {
      setLoadingNotifications(false)
    }
  }

  // 定时刷新通知数量（每30秒）
  useEffect(() => {
    loadNotifications()
    const interval = setInterval(loadNotifications, 30000)
    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    loadNotifications()
  }, [])

  // 点击通知跳转到工单详情
  const handleNotificationClick = (ticketId: number) => {
    navigate(`/tickets/${ticketId}`)
  }

  // 通知下拉菜单内容
  const notificationContent = (
    <div className="w-80 bg-white rounded-lg shadow-lg border border-gray-100 ml-auto">
      <div className="px-4 py-3 border-b border-gray-100 flex items-center justify-between">
        <span className="font-medium text-gray-700">待处理工单</span>
        <button 
          onClick={() => { loadNotifications(); navigate('/tickets') }}
          className="text-sm text-primary-500 hover:text-primary-600"
        >
          查看全部
        </button>
      </div>
      <div className="max-h-80 overflow-y-auto">
        {loadingNotifications ? (
          <div className="py-8 text-center">
            <Spin size="small" />
          </div>
        ) : notifications.length === 0 ? (
          <Empty 
            image={Empty.PRESENTED_IMAGE_SIMPLE} 
            description="暂无待处理工单"
            className="py-6"
          />
        ) : (
          <List
            dataSource={notifications}
            renderItem={(item: any) => (
              <List.Item 
                className="px-4 py-3 hover:bg-gray-50 cursor-pointer transition-colors"
                onClick={() => handleNotificationClick(item.id)}
              >
                <List.Item.Meta
                  avatar={
                    <div className="w-8 h-8 rounded-full bg-orange-100 flex items-center justify-center">
                      <ExclamationCircleOutlined className="text-orange-500" />
                    </div>
                  }
                  title={<span className="text-sm font-medium">{item.title}</span>}
                  description={
                    <div className="text-xs text-gray-400">
                      <span className="capitalize">{item.priority || 'normal'}</span> · 
                      创建于 {new Date(item.created_at).toLocaleDateString()}
                    </div>
                  }
                />
              </List.Item>
            )}
          />
        )}
      </div>
    </div>
  )

  const menuItems = [
    {
      key: '/',
      icon: <DashboardOutlined />,
      label: '工作台',
    },
    {
      key: '/tickets',
      icon: <FileTextOutlined />,
      label: '工单管理',
    },
    {
      key: '/faq',
      icon: <QuestionCircleOutlined />,
      label: 'FAQ管理',
    },
    {
      key: '/teams',
      icon: <TeamOutlined />,
      label: '客服组',
    },
    {
      key: '/users',
      icon: <UserOutlined />,
      label: '用户管理',
    },
    {
      key: '/agent',
      icon: <RobotOutlined />,
      label: '智能体演示',
    },
  ]

  const userMenuItems = [
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      danger: true,
    },
  ]

  const handleMenuClick = (key: string) => {
    navigate(key)
  }

  const handleUserMenuClick = ({ key }: { key: string }) => {
    if (key === 'logout') {
      logout()
      navigate('/login')
    }
  }

  return (
    <Layout className="min-h-screen">
      <Sider
        trigger={null}
        collapsible
        collapsed={collapsed}
        className="!bg-white shadow-lg"
        width={240}
        collapsedWidth={80}
      >
        <div className={`h-20 flex items-center justify-center ${collapsed ? 'px-2' : 'px-4'}`}>
          {collapsed ? (
            <RobotOutlined className="text-3xl text-primary-500" />
          ) : (
            <div className="flex items-center gap-3">
              <RobotOutlined className="text-3xl text-primary-500" />
              <span className="font-bold text-xl text-gray-700">工单智能体</span>
            </div>
          )}
        </div>
        <Menu
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => handleMenuClick(key)}
          className="border-r-0 !text-base"
          style={{ fontSize: '16px' }}
        />
      </Sider>
      <Layout>
        <Header className="!bg-white !px-6 !h-16 !leading-16 shadow-sm flex items-center justify-between">
          <div className="flex items-center">
            <button
              onClick={() => setCollapsed(!collapsed)}
              className="text-xl p-2 rounded hover:bg-gray-100 transition-colors"
            >
              {collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
            </button>
            <span className="ml-4 text-gray-600 text-lg font-medium">
              {menuItems.find((item) => item.key === location.pathname)?.label || '工作台'}
            </span>
          </div>
          <div className="flex items-center gap-5">
            <Dropdown
              popupRender={() => notificationContent}
              trigger={['click']}
              placement="bottomRight"
            >
              <Badge count={pendingCount} size="small" overflowCount={99}>
                <BellOutlined className="text-2xl text-gray-500 cursor-pointer hover:text-primary-500 transition-colors" />
              </Badge>
            </Dropdown>
            <Dropdown
              menu={{ items: userMenuItems, onClick: handleUserMenuClick }}
              placement="bottomRight"
            >
              <div className="flex items-center gap-3 cursor-pointer">
                <Avatar
                  size={40}
                  style={{ backgroundColor: '#1898ff' }}
                  icon={<UserOutlined />}
                />
                <div className="hidden md:block">
                  <div className="text-base font-medium text-gray-700">{user?.full_name || '用户'}</div>
                  <div className="text-sm text-gray-400">{user?.role === 'admin' ? '管理员' : user?.role === 'manager' ? '主管' : '客服'}</div>
                </div>
              </div>
            </Dropdown>
          </div>
        </Header>
        <Content className="!p-6">
          <div className="animate-fadeIn">
            {children}
          </div>
        </Content>
      </Layout>
    </Layout>
  )
}

export default MainLayout
