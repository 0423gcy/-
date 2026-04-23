import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Card, Form, Input, Button, message } from 'antd'
import { ArrowLeftOutlined, SendOutlined } from '@ant-design/icons'
import { ticketApi } from '../../api'

const { TextArea } = Input

const TicketCreate = () => {
  const [form] = Form.useForm()
  const [loading, setLoading] = useState(false)
  const [analyzing, setAnalyzing] = useState(false)
  const navigate = useNavigate()

  const onFinish = async (values: any, autoAnalyze: boolean = true) => {
    setLoading(true)
    try {
      const response = await ticketApi.create(values, { params: { auto_analyze: autoAnalyze } })
      message.success('工单创建成功！')
      if (autoAnalyze) {
        navigate(`/tickets/${response.data.id}`)
      } else {
        navigate('/tickets')
      }
    } catch (error) {
      message.error('创建工单失败')
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = (values: any) => {
    onFinish(values, true)
  }

  const handleDraft = (values: any) => {
    onFinish(values, false)
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div className="flex items-center gap-4">
        <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/tickets')}>
          返回
        </Button>
        <h1 className="text-2xl font-bold text-gray-800">创建工单</h1>
      </div>

      <Card className="border-0 shadow-md">
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          initialValues={{}}
        >
          <Form.Item
            name="title"
            label="工单标题"
            rules={[{ required: true, message: '请输入工单标题' }]}
          >
            <Input placeholder="请简要描述您的问题" />
          </Form.Item>

          <Form.Item
            name="content"
            label="工单内容"
            rules={[{ required: true, message: '请输入工单详细内容' }]}
          >
            <TextArea
              rows={6}
              placeholder="请详细描述您遇到的问题，包括：问题描述、发生时间、操作步骤等信息"
            />
          </Form.Item>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Form.Item name="customer_name" label="客户姓名">
              <Input placeholder="请输入客户姓名" />
            </Form.Item>

            <Form.Item name="customer_email" label="客户邮箱">
              <Input placeholder="请输入客户邮箱" />
            </Form.Item>
          </div>

          <Form.Item name="customer_id" label="客户ID">
            <Input placeholder="请输入客户ID" />
          </Form.Item>

          <Form.Item className="mb-0">
            <div className="flex gap-4 justify-end">
              <Button onClick={() => navigate('/tickets')}>取消</Button>
              <Button onClick={() => form.submit()}>提交并分析</Button>
            </div>
          </Form.Item>
        </Form>
      </Card>

      <Card className="border-0 shadow-md bg-blue-50">
        <div className="flex items-start gap-3">
          <div className="text-blue-500 text-xl">💡</div>
          <div>
            <div className="font-medium text-blue-800 mb-1">提示</div>
            <div className="text-sm text-blue-600">
              创建工单后，系统将自动进行AI分析，包括：
              <ul className="mt-2 space-y-1">
                <li>• 工单类型自动分类</li>
                <li>• 优先级智能评估</li>
                <li>• 生产线自动识别</li>
                <li>• FAQ智能匹配</li>
                <li>• 客服组自动分配</li>
              </ul>
            </div>
          </div>
        </div>
      </Card>
    </div>
  )
}

export default TicketCreate
