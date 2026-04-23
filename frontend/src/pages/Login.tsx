import { useState } from 'react'
import { Form, Input, Button, Card, message, Checkbox } from 'antd'
import { UserOutlined, LockOutlined, RobotOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { userApi } from '../api'
import { useAuthStore } from '../store/auth'

const Login = () => {
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()
  const { login } = useAuthStore()

  const onFinish = async (values: any) => {
    setLoading(true)
    try {
      const response = await userApi.login(values)
      login(response.data.access_token, response.data.user)
      message.success('登录成功！')
      navigate('/')
    } catch (error: any) {
      message.error(error.response?.data?.detail || '登录失败，请检查用户名和密码')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-50 via-white to-primary-100 p-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-primary-500 mb-4">
            <RobotOutlined className="text-3xl text-white" />
          </div>
          <h1 className="text-2xl font-bold text-gray-800">客服工单分流智能体</h1>
          <p className="text-gray-500 mt-2">智能工单分类 · 自动优先级判断 · FAQ智能问答</p>
        </div>
        
        <Card className="shadow-xl border-0" bordered={false}>
          <Form
            name="login"
            onFinish={onFinish}
            autoComplete="off"
            size="large"
            layout="vertical"
          >
            <Form.Item
              name="username"
              rules={[{ required: true, message: '请输入用户名' }]}
            >
              <Input
                prefix={<UserOutlined className="text-gray-400" />}
                placeholder="用户名"
              />
            </Form.Item>

            <Form.Item
              name="password"
              rules={[{ required: true, message: '请输入密码' }]}
            >
              <Input.Password
                prefix={<LockOutlined className="text-gray-400" />}
                placeholder="密码"
              />
            </Form.Item>

            <Form.Item>
              <div className="flex justify-between items-center">
                <Checkbox>记住我</Checkbox>
                <a className="text-primary-500">忘记密码？</a>
              </div>
            </Form.Item>

            <Form.Item>
              <Button
                type="primary"
                htmlType="submit"
                loading={loading}
                block
                className="h-11"
              >
                登录
              </Button>
            </Form.Item>
          </Form>
          
          <div className="mt-6 p-4 bg-gray-50 rounded-lg">
            <p className="text-xs text-gray-500 mb-2">测试账号：</p>
            <div className="text-xs text-gray-600 space-y-1">
              <p>管理员：admin / admin123</p>
              <p>客服：agent1 / agent123</p>
            </div>
          </div>
        </Card>
      </div>
    </div>
  )
}

export default Login
