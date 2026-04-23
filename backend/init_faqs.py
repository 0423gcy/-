"""Initialize FAQ knowledge base"""
import sys
import os

# 添加backend目录到路径
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)
os.chdir(backend_dir)

from dotenv import load_dotenv
load_dotenv(os.path.join(backend_dir, '.env'))

from app.core.database import SessionLocal
from app.models.faq import FAQ

# FAQ data
FAQS = [
    # 账号问题 (account)
    {"question": "密码忘记了怎么办", "answer": "您可以通过以下方式重置密码：\n1. 在登录页面点击「忘记密码」\n2. 输入注册邮箱或手机号\n3. 系统会发送重置链接到您的邮箱/手机\n4. 点击链接设置新密码\n\n如果收不到邮件，请检查垃圾箱，或联系客服协助处理。", "category": "account", "keywords": "密码,忘记,重置,登录,账号"},
    {"question": "账号被锁定怎么解锁", "answer": "账号被锁定通常是因为连续输入错误密码多次。为了保护您的账号安全，系统会自动锁定。\n\n解锁方法：\n1. 等待30分钟后自动解锁\n2. 或联系客服提供身份证明后人工解锁\n\n建议设置安全的密码并开启两步验证。", "category": "account", "keywords": "锁定,解锁,账号,冻结,封禁"},
    {"question": "如何修改登录密码", "answer": "修改密码步骤：\n1. 登录账号后点击右上角头像\n2. 进入「账号设置」\n3. 选择「安全设置」\n4. 点击「修改密码」\n5. 输入原密码和新密码确认\n\n新密码要求：至少8位，包含字母和数字", "category": "account", "keywords": "修改,密码,安全,更换"},
    {"question": "无法登录账号", "answer": "登录问题排查：\n1. 检查网络连接是否正常\n2. 确认账号密码输入正确\n3. 清除浏览器缓存后重试\n4. 尝试使用验证码登录\n5. 检查是否开启了登录保护\n\n如仍无法解决，请联系客服。", "category": "account", "keywords": "登录,账号,无法登录,报错"},
    {"question": "账号注册失败", "answer": "注册失败可能原因：\n1. 邮箱/手机号已被注册\n2. 密码强度不足（需8位以上，包含字母数字）\n3. 验证码输入错误\n4. 网络连接不稳定\n\n建议：\n- 换一个邮箱或手机号重新注册\n- 使用更复杂的密码\n- 刷新页面重试", "category": "account", "keywords": "注册,失败,无法注册,报错"},
    {"question": "如何注销账号", "answer": "账号注销须知：\n1. 注销后所有数据无法恢复\n2. 未完成的订单需处理完毕\n3. 账户余额需提前提现\n\n注销路径：\n设置 → 账号安全 → 账号注销\n\n如有疑问请联系客服协助。", "category": "account", "keywords": "注销,删除,账号,关闭"},

    # 退款问题 (refund)
    {"question": "申请退款多久到账", "answer": "退款到账时间：\n\n💳 原路退回（支付渠道）：\n- 支付宝/微信：1-3个工作日\n- 银行卡：3-7个工作日\n\n📦 退到账户余额：\n- 即时到账\n\n特殊情况可能延长，请耐心等待。如超时未到账，请联系客服查询。", "category": "refund", "keywords": "退款,到账,时间,多久"},
    {"question": "退款申请被拒绝怎么办", "answer": "退款申请被拒的常见原因：\n1. 超过退款期限（签收后7天内）\n2. 商品已使用/损坏\n3. 非质量问题\n4. 定制商品不支持退货\n\n解决方案：\n- 查看拒绝原因\n- 如有异议可申请平台仲裁\n- 保留证据（照片、视频）\n- 联系客服进一步沟通", "category": "refund", "keywords": "拒绝,退款被拒,申诉,仲裁"},
    {"question": "如何申请退款", "answer": "退款申请流程：\n\n1. 进入「我的订单」\n2. 找到需要退款的订单\n3. 点击「申请退款」\n4. 选择退款原因\n5. 提交申请等待审核\n\n审核通过后：\n- 实物商品需寄回\n- 服务/虚拟商品直接退款\n\n如有疑问联系客服。", "category": "refund", "keywords": "申请,退款,退货,流程"},

    # 支付问题 (payment)
    {"question": "支付失败怎么处理", "answer": "支付失败常见原因及解决方法：\n\n💳 银行卡：\n- 余额不足 → 充值后重试\n- 银行风控 → 联系银行授权\n- 卡片过期 → 更新卡片信息\n\n📱 第三方支付：\n- 余额不足 → 充值后重试\n- 网络问题 → 切换网络重试\n\n💡 建议：\n- 更换支付方式\n- 联系客服获取帮助", "category": "payment", "keywords": "支付,失败,无法支付,银行卡,支付宝,微信"},
    {"question": "如何开具发票", "answer": "发票开具说明：\n\n📄 普通发票：\n- 订单完成后可自助开票\n- 进入订单详情 → 申请开票\n\n🧾 增值税专用发票：\n- 需要企业认证\n- 联系客服提供开票信息\n\n⏰ 开票时限：\n- 订单完成后30天内可申请\n\n如需帮助请联系客服。", "category": "payment", "keywords": "发票,开票,报销,增值税"},

    # 物流问题 (logistics)
    {"question": "快递一直没送到", "answer": "快递延迟处理方案：\n\n📍 首先确认：\n1. 查看物流详情了解最新状态\n2. 是否有快递员联系过您\n3. 是否在驿站/快递柜\n\n🕐 延迟原因：\n- 节假日高峰期\n- 恶劣天气影响\n- 偏远地区配送慢\n\n📞 解决方案：\n- 联系快递员（物流页面有电话）\n- 联系客服催单\n- 申请退款或补发", "category": "logistics", "keywords": "快递,配送,延迟,没到,物流"},
    {"question": "如何修改收货地址", "answer": "修改收货地址说明：\n\n⏰ 时效要求：\n- 发货前可修改\n- 发货后需联系客服协助\n\n📝 修改方式：\n1. 进入订单详情\n2. 点击「修改地址」\n3. 输入新地址保存\n\n⚠️ 注意：\n- 订单已发货可能产生额外费用\n- 部分商品不支持修改", "category": "logistics", "keywords": "地址,修改,收货地址,更改"},
    {"question": "快递丢失怎么办", "answer": "快递丢失处理流程：\n\n🔍 确认丢失：\n1. 查看物流连续3天无更新\n2. 联系快递公司确认\n3. 确认收件地址有人签收\n\n📋 申请理赔：\n1. 提交丢件证明\n2. 提供订单截图\n3. 平台/快递公司理赔\n\n💰 赔偿标准：\n- 未保价：最高赔偿500元\n- 保价：按声明价值赔偿\n\n请第一时间联系客服处理。", "category": "logistics", "keywords": "丢失,快递丢失,理赔,赔偿"},
    {"question": "如何查询物流信息", "answer": "物流查询方式：\n\n📱 手机端：\n1. 进入「我的订单」\n2. 点击订单查看物流\n3. 可实时追踪快递位置\n\n💻 电脑端：\n1. 登录官网\n2. 进入订单中心\n3. 查看物流详情\n\n🔍 第三方查询：\n- 使用快递100等平台\n- 输入快递单号查询", "category": "logistics", "keywords": "查询,物流,快递单号,追踪"},
    {"question": "收到快递破损怎么处理", "answer": "收到破损包裹处理方法：\n\n📷 第一时间：\n1. 全程录像开箱过程\n2. 拍照保留证据（包裹外观+商品）\n3. 不要签收破损包裹\n\n📋 申请售后：\n1. 24小时内联系客服\n2. 上传开箱视频和照片\n3. 提供快递单号\n\n💡 解决方案：\n- 重新发货\n- 退款\n- 部分赔偿", "category": "logistics", "keywords": "破损,损坏,包裹,开箱,签收"},

    # 产品问题 (product)
    {"question": "收到的商品与描述不符", "answer": "货不对板处理方案：\n\n📷 保留证据：\n1. 拍照商品细节\n2. 保存商品描述截图\n3. 对比差异点\n\n📋 申请售后：\n1. 进入订单申请售后\n2. 选择「商品与描述不符」\n3. 上传证据\n\n💡 解决方案：\n- 退换货（运费商家承担）\n- 部分退款\n- 继续使用获取补偿\n\n请在签收后7天内申请处理。", "category": "product", "keywords": "货不对板,描述不符,图片不符,实物不符"},
    {"question": "商品有质量问题怎么办", "answer": "质量问题处理流程：\n\n🔍 首先确认：\n1. 是否为正品\n2. 是否在质保期内\n3. 是否有购买凭证\n\n📋 申请售后：\n1. 拍照/视频记录问题\n2. 联系客服说明情况\n3. 提供订单信息\n\n💡 解决方案：\n- 7天内可退换货\n- 维修或换货\n- 申请赔偿\n\n保留好购买凭证和证据。", "category": "product", "keywords": "质量,问题,故障,损坏,瑕疵"},

    # 咨询类 (consult)
    {"question": "优惠券怎么使用", "answer": "优惠券使用指南：\n\n📋 使用条件：\n1. 达到优惠券门槛金额\n2. 在有效期内使用\n3. 部分商品不可用\n\n💡 使用步骤：\n1. 挑选商品加入购物车\n2. 进入结算页面\n3. 选择可用优惠券\n4. 点击「确定使用」\n5. 提交订单\n\n⚠️ 注意：\n- 优惠券不可叠加\n- 一笔订单只能用一张", "category": "consult", "keywords": "优惠券,红包,抵扣,使用"},
    {"question": "积分有什么用", "answer": "积分用途说明：\n\n🛒 积分用途：\n1. 抵现：100积分=1元\n2. 兑换礼品\n3. 参与抽奖\n4. 升级会员等级\n\n📈 积分获取：\n1. 购物消费\n2. 评价订单\n3. 每日签到\n4. 活动奖励\n\n💡 积分查询：\n我的 → 会员中心 → 积分明细", "category": "consult", "keywords": "积分,会员,兑换,抵扣"},
    {"question": "如何联系人工客服", "answer": "联系我们：\n\n📞 客服热线：\n400-XXX-XXXX（9:00-21:00）\n\n💬 在线客服：\n- APP内：右下角「客服」图标\n- 官网：右下角聊天窗口\n\n📧 邮件：\nsupport@example.com\n\n💬 社交媒体：\n- 微信公众号\n- 官方微博\n\n⏰ 回复时间：\n工作日24小时内回复", "category": "consult", "keywords": "客服,联系,人工,电话,热线"},
    {"question": "会员等级有什么区别", "answer": "会员等级权益：\n\n⭐ 普通会员：\n- 基础购物折扣\n\n🌟 银卡会员：\n- 9.5折优惠\n- 专属客服\n- 免运费券\n\n💎 金卡会员：\n- 9折优惠\n- 优先发货\n- 专属优惠券\n- 免费礼品包装\n\n👑 黑金会员：\n- 8.8折优惠\n- 1对1专属服务\n- 生日礼包\n- 限量产品优先购买", "category": "consult", "keywords": "会员,等级,权益,VIP,升级"},
    {"question": "支持哪些支付方式", "answer": "支付方式说明：\n\n💳 在线支付：\n- 支付宝\n- 微信支付\n- 银行卡（支持所有主流银行）\n- Apple Pay / Huawei Pay\n\n🏦 其他方式：\n-货到付款（部分地区）\n- 企业转账\n\n💡 温馨提示：\n- 部分支付方式有额度限制\n- 具体以支付页面为准", "category": "consult", "keywords": "支付,方式,支付宝,微信,银行卡"},
    {"question": "订单什么时候发货", "answer": "发货时间说明：\n\n📦 普通商品：\n- 下单后24-48小时内发货\n- 周末节假日顺延\n\n🚚 预售商品：\n- 按页面标注时间发货\n- 预售结束7天内\n\n📬 发货通知：\n- 订单状态变为「已发货」\n- 收到短信/推送通知\n- 可查看物流单号\n\n⚠️ 节假日可能延迟", "category": "consult", "keywords": "发货,时间,多久,发货时间"},
    {"question": "如何取消订单", "answer": "取消订单说明：\n\n⏰ 取消条件：\n- 发货前可取消\n- 已发货需收货后退货\n\n📋 取消步骤：\n1. 进入「我的订单」\n2. 找到目标订单\n3. 点击「取消订单」\n4. 选择取消原因\n5. 确认取消\n\n💰 退款：\n- 已支付金额原路退回\n- 1-7个工作日到账", "category": "consult", "keywords": "取消,订单,撤销,退订"},
    {"question": "如何查看订单详情", "answer": "查看订单步骤：\n\n📱 手机端：\n1. 打开APP\n2. 点击「我的」\n3. 进入「我的订单」\n4. 点击订单查看详情\n\n💻 电脑端：\n1. 登录官网\n2. 进入「我的订单」\n3. 查看订单状态和详情\n\n📋 订单详情包含：\n- 商品信息\n- 物流进度\n- 支付信息\n- 发票信息", "category": "consult", "keywords": "查看,订单,详情,订单信息"},
    {"question": "支持哪些配送方式", "answer": "配送方式说明：\n\n🚚 普通快递：\n- 3-7天送达\n- 全国大部分地区覆盖\n\n⚡ 顺丰/京东：\n- 1-3天送达\n- 部分地区次日达\n\n🏪 自提点：\n- 下单后选择就近自提点\n- 收到通知后取货\n\n🕐 预约配送：\n- 指定日期和时间段\n- 需额外支付费用", "category": "consult", "keywords": "配送,快递,自提,送货"},
    {"question": "签收后发现问题还能退货吗", "answer": "签收后发现问题处理：\n\n✅ 可以退货的情况：\n1. 商品损坏/缺失\n2. 商品与描述不符\n3. 发错商品\n\n⏰ 时限要求：\n- 7天内可申请退换货\n- 保留商品原包装和配件\n\n📋 退货流程：\n1. 联系客服说明情况\n2. 拍照/视频保留证据\n3. 申请售后\n4. 寄回商品\n5. 等待退款", "category": "consult", "keywords": "退货,售后,签收后,退换货"},
    {"question": "订单出现异常怎么处理", "answer": "订单异常处理：\n\n⚠️ 常见异常：\n1. 支付后无订单\n2. 重复扣款\n3. 订单状态不更新\n4. 金额显示错误\n\n📋 解决方法：\n1. 刷新页面重试\n2. 退出账号重新登录\n3. 检查支付记录\n4. 联系客服处理\n\n📞 如遇重复扣款，金额会在1-7个工作日内退回。", "category": "consult", "keywords": "异常,问题,错误,重复扣款,订单异常"},

    # 投诉类 (complaint)
    {"question": "对服务不满意如何投诉", "answer": "投诉渠道：\n\n📞 电话投诉：\n400-XXX-XXXX\n\n💬 在线投诉：\n- APP内联系客服\n- 官网在线客服\n\n📧 邮件投诉：\ncomplaint@example.com\n\n📝 投诉内容：\n1. 订单编号\n2. 问题描述\n3. 相关凭证\n4. 期望解决方案\n\n⏰ 处理时效：\n投诉后24小时内回复", "category": "complaint", "keywords": "投诉,举报,差评,不满,服务态度"},
    {"question": "商家不处理售后怎么办", "answer": "商家不处理售后解决方案：\n\n📋 处理步骤：\n1. 保留聊天记录和凭证\n2. 多次联系商家催促\n3. 申请平台介入\n\n🛡️ 平台介入：\n1. 进入订单详情\n2. 点击「申请平台仲裁」\n3. 提交证据\n4. 等待平台处理\n\n💡 温馨提示：\n保留好所有沟通记录和凭证，平台会公正处理。", "category": "complaint", "keywords": "商家,不理赔,不处理,售后,平台介入"},
    {"question": "延迟发货如何索赔", "answer": "延迟发货赔偿说明：\n\n📋 赔偿标准：\n1. 超时未发货：\n   - 商家发红包补偿\n   - 或无门槛优惠券\n\n2. 物流延迟：\n   - 提供证明可申请部分退款\n\n📝 申请步骤：\n1. 联系商家说明情况\n2. 商家确认后主动赔付\n3. 如商家不配合，申请平台介入\n\n💡 超时赔付：\n- 发货超时72小时可申请退款\n- 退款后订单自动取消", "category": "complaint", "keywords": "延迟,发货,超时,索赔,赔偿"},

    # 技术支持 (tech_support)
    {"question": "APP闪退怎么解决", "answer": "APP闪退解决方法：\n\n📱 清理缓存：\n1. 设置 → 应用 → 找到APP\n2. 点击「清除缓存」\n3. 重新打开APP\n\n🔄 更新版本：\n1. 应用商店检查更新\n2. 下载最新版本\n\n📦 重装APP：\n1. 卸载当前版本\n2. 重新下载安装\n\n⚠️ 注意：\n- 清除缓存不会删除账号数据\n- 重装前确认账号已绑定", "category": "tech_support", "keywords": "闪退,崩溃,APP,软件,打不开"},
    {"question": "如何更新到最新版本", "answer": "版本更新方法：\n\n📱 手机端：\n1. 打开应用商店\n2. 搜索APP名称\n3. 点击「更新」\n\n💻 电脑端：\n1. 官网下载最新安装包\n2. 覆盖安装\n\n⚡ 自动更新：\n- 设置中开启自动更新\n- 新版本发布后自动下载\n\n💡 建议：\n定期更新以获得最新功能和修复。", "category": "tech_support", "keywords": "更新,升级,版本,新版本"},
    {"question": "页面加载很慢怎么办", "answer": "页面加载慢解决方法：\n\n🌐 网络排查：\n1. 切换WiFi/移动网络\n2. 开启/关闭飞行模式\n3. 重启路由器\n\n📱 APP优化：\n1. 清除APP缓存\n2. 关闭后台运行的应用\n3. 重启手机\n\n🖥️ 浏览器：\n1. 清除浏览器缓存\n2. 尝试其他浏览器\n3. 关闭扩展插件\n\n💡 如问题持续，可能是服务器问题，等待修复即可。", "category": "tech_support", "keywords": "加载,慢,卡顿,网络,页面打不开"},

    # 建议类 (suggestion)
    {"question": "功能建议如何提交", "answer": "功能建议提交方式：\n\n💬 在线提交：\n- APP内「意见反馈」\n- 官网「用户反馈」入口\n\n📧 邮件反馈：\nsuggestion@example.com\n\n📝 建议格式：\n1. 建议功能描述\n2. 使用场景说明\n3. 期望的效果\n4. 可附上参考截图\n\n💡 采纳奖励：\n优质建议有机会获得积分奖励！", "category": "suggestion", "keywords": "建议,功能,反馈,意见,改进"},
    {"question": "为什么没有某个功能", "answer": "关于功能开发说明：\n\n🔄 功能开发周期：\n新功能需要经过：\n1. 需求调研\n2. 产品设计\n3. 技术开发\n4. 测试验证\n5. 分批上线\n\n📋 查看进度：\n- 关注官方公告\n- 加入用户群反馈\n\n💡 临时替代方案：\n可联系客服获取临时解决方案\n\n感谢您的建议，我们会认真评估！", "category": "suggestion", "keywords": "功能,缺少,没有,需求,开发"},
]

def init_faqs():
    """Initialize FAQ database"""
    db = SessionLocal()
    
    # Check existing
    existing_count = db.query(FAQ).count()
    print(f"现有 FAQ 数量: {existing_count}")
    
    # Clear existing (optional - remove if you want to keep existing)
    if existing_count > 0:
        print("知识库已有数据，跳过初始化")
        db.close()
        return
    
    # Add FAQs
    for faq_data in FAQS:
        faq = FAQ(
            question=faq_data["question"],
            answer=faq_data["answer"],
            category=faq_data["category"],
            keywords=faq_data.get("keywords", ""),
            is_active=True
        )
        db.add(faq)
    
    db.commit()
    new_count = db.query(FAQ).count()
    print(f"✅ FAQ 初始化完成！共导入 {new_count} 条")
    
    db.close()

if __name__ == "__main__":
    init_faqs()
