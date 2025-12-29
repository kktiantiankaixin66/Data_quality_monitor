"""告警通知功能模块"""

import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import List, Dict, Any

from src.utils.database import get_db_session
from src.models import QualityAlert, CheckResult, QualityRule, DataSource

logger = logging.getLogger(__name__)

class AlertManager:
    """告警管理器，负责发送各类数据质量告警"""
    
    def __init__(self, config: Dict[str, Any]):
        """初始化告警管理器
        
        Args:
            config: 告警配置，包含邮件服务器、发件人、收件人等信息
        """
        self.config = config
        self.enabled = config.get('ALERT_ENABLED', True)
        
        # 邮件配置
        self.email_config = {
            'SMTP_SERVER': config.get('SMTP_SERVER', 'smtp.example.com'),
            'SMTP_PORT': config.get('SMTP_PORT', 587),
            'SMTP_USERNAME': config.get('SMTP_USERNAME'),
            'SMTP_PASSWORD': config.get('SMTP_PASSWORD'),
            'FROM_EMAIL': config.get('FROM_EMAIL', 'alert@dataqualitymonitor.com'),
            'TO_EMAILS': config.get('TO_EMAILS', []),
            'CC_EMAILS': config.get('CC_EMAILS', []),
        }
    
    def send_email_alert(self, subject: str, body: str, to_emails: List[str] = None) -> bool:
        """发送邮件告警
        
        Args:
            subject: 邮件主题
            body: 邮件内容
            to_emails: 收件人列表，如果为None则使用配置中的收件人
            
        Returns:
            bool: 是否发送成功
        """
        if not self.enabled:
            logger.info(f"告警功能已禁用，跳过发送邮件: {subject}")
            return True
        
        try:
            # 创建邮件
            msg = MIMEMultipart()
            msg['From'] = self.email_config['FROM_EMAIL']
            
            # 设置收件人
            if to_emails:
                msg['To'] = ', '.join(to_emails)
            else:
                msg['To'] = ', '.join(self.email_config['TO_EMAILS'])
                to_emails = self.email_config['TO_EMAILS']
            
            # 设置抄送
            if self.email_config['CC_EMAILS']:
                msg['CC'] = ', '.join(self.email_config['CC_EMAILS'])
                to_emails.extend(self.email_config['CC_EMAILS'])
            
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'html', 'utf-8'))
            
            # 连接到SMTP服务器并发送邮件
            with smtplib.SMTP(self.email_config['SMTP_SERVER'], self.email_config['SMTP_PORT']) as server:
                server.starttls()
                server.login(self.email_config['SMTP_USERNAME'], self.email_config['SMTP_PASSWORD'])
                server.send_message(msg)
            
            logger.info(f"邮件告警发送成功: {subject}")
            return True
            
        except Exception as e:
            logger.error(f"发送邮件告警失败: {e}")
            return False
    
    def create_alert(self, check_result: CheckResult, session = None) -> QualityAlert:
        """创建告警记录
        
        Args:
            check_result: 检查结果对象
            session: 数据库会话，如果为None则创建新会话
            
        Returns:
            QualityAlert: 创建的告警对象
        """
        created_session = False
        if session is None:
            session = get_db_session()
            created_session = True
        
        try:
            # 获取关联的规则和数据源
            rule = session.query(QualityRule).get(check_result.rule_id)
            data_source = session.query(DataSource).get(check_result.data_source_id)
            
            # 创建告警记录
            alert = QualityAlert(
                rule_id=check_result.rule_id,
                rule_name=rule.rule_name if rule else '未知规则',
                data_source_id=check_result.data_source_id,
                data_source_name=data_source.name if data_source else '未知数据源',
                data_table=check_result.data_table,
                check_time=check_result.check_time,
                alert_level=check_result.status,
                alert_message=f"数据质量检查失败: {check_result.error_message}",
                error_details=check_result.error_details,
                alert_status='unprocessed'
            )
            
            session.add(alert)
            session.commit()
            
            logger.info(f"创建告警记录成功: {alert.id}")
            return alert
            
        except Exception as e:
            session.rollback()
            logger.error(f"创建告警记录失败: {e}")
            raise
        finally:
            if created_session:
                session.close()
    
    def send_quality_alert(self, check_result: CheckResult, session = None) -> bool:
        """发送数据质量告警
        
        Args:
            check_result: 检查结果对象
            session: 数据库会话，如果为None则创建新会话
            
        Returns:
            bool: 是否发送成功
        """
        if check_result.status != 'failed':
            logger.info(f"检查结果状态不是失败，跳过发送告警: {check_result.id}")
            return True
        
        created_session = False
        if session is None:
            session = get_db_session()
            created_session = True
        
        try:
            # 获取关联的规则和数据源
            rule = session.query(QualityRule).get(check_result.rule_id)
            data_source = session.query(DataSource).get(check_result.data_source_id)
            
            # 创建告警记录
            alert = self.create_alert(check_result, session)
            
            # 准备邮件内容
            subject = f"【数据质量告警】{rule.rule_name if rule else '未知规则'} 检查失败"
            
            body = f"""
            <html>
            <body>
                <h2>数据质量告警通知</h2>
                <p>您好，以下数据质量检查失败，请及时处理：</p>
                
                <table border="1" cellspacing="0" cellpadding="5">
                    <tr>
                        <th>告警ID</th>
                        <td>{alert.id}</td>
                    </tr>
                    <tr>
                        <th>告警时间</th>
                        <td>{alert.created_at.strftime('%Y-%m-%d %H:%M:%S')}</td>
                    </tr>
                    <tr>
                        <th>告警级别</th>
                        <td>{alert.alert_level}</td>
                    </tr>
                    <tr>
                        <th>规则名称</th>
                        <td>{alert.rule_name}</td>
                    </tr>
                    <tr>
                        <th>数据源</th>
                        <td>{alert.data_source_name}</td>
                    </tr>
                    <tr>
                        <th>数据表</th>
                        <td>{alert.data_table}</td>
                    </tr>
                    <tr>
                        <th>检查时间</th>
                        <td>{alert.check_time.strftime('%Y-%m-%d %H:%M:%S')}</td>
                    </tr>
                    <tr>
                        <th>错误信息</th>
                        <td>{alert.alert_message}</td>
                    </tr>
                    <tr>
                        <th>错误详情</th>
                        <td>{alert.error_details}</td>
                    </tr>
                </table>
                
                <p>请登录数据质量监控平台查看详细信息和处理。</p>
                <p><a href="http://localhost:5000">数据质量监控平台</a></p>
                
                <p>此致，<br>数据质量监控系统</p>
            </body>
            </html>
            """
            
            # 发送邮件告警
            return self.send_email_alert(subject, body)
            
        except Exception as e:
            logger.error(f"发送数据质量告警失败: {e}")
            return False
        finally:
            if created_session:
                session.close()
    
    def send_daily_summary(self, date: datetime = None) -> bool:
        """发送每日数据质量汇总报告
        
        Args:
            date: 报告日期，如果为None则使用当前日期
            
        Returns:
            bool: 是否发送成功
        """
        from sqlalchemy import func
        
        if not self.enabled:
            logger.info("告警功能已禁用，跳过发送每日汇总")
            return True
        
        session = get_db_session()
        try:
            # 设置日期
            if date is None:
                date = datetime.now()
            
            # 查询当日的检查结果统计
            summary_date = date.date()
            
            # 按状态统计
            status_counts = session.query(
                CheckResult.status,
                func.count(CheckResult.id).label('count')
            ).filter(
                func.date(CheckResult.check_time) == summary_date
            ).group_by(CheckResult.status).all()
            
            # 按规则统计
            rule_counts = session.query(
                QualityRule.rule_name,
                CheckResult.status,
                func.count(CheckResult.id).label('count')
            ).join(
                QualityRule, CheckResult.rule_id == QualityRule.id
            ).filter(
                func.date(CheckResult.check_time) == summary_date
            ).group_by(QualityRule.rule_name, CheckResult.status).all()
            
            # 按数据源统计
            source_counts = session.query(
                DataSource.name,
                CheckResult.status,
                func.count(CheckResult.id).label('count')
            ).join(
                DataSource, CheckResult.data_source_id == DataSource.id
            ).filter(
                func.date(CheckResult.check_time) == summary_date
            ).group_by(DataSource.name, CheckResult.status).all()
            
            # 准备邮件内容
            subject = f"【数据质量日报】{summary_date.strftime('%Y-%m-%d')}"
            
            body = f"""
            <html>
            <body>
                <h2>数据质量监控日报</h2>
                <p>以下是{summary_date.strftime('%Y-%m-%d')}的数据质量检查汇总报告：</p>
                
                <h3>1. 总体检查结果</h3>
                <table border="1" cellspacing="0" cellpadding="5">
                    <tr>
                        <th>状态</th>
                        <th>数量</th>
                    </tr>
            """
            
            total_count = 0
            for status, count in status_counts:
                body += f"""
                    <tr>
                        <td>{status}</td>
                        <td>{count}</td>
                    </tr>
                """
                total_count += count
            
            body += f"""
                    <tr>
                        <th>总计</th>
                        <th>{total_count}</th>
                    </tr>
                </table>
            """
            
            # 添加按规则统计的结果
            if rule_counts:
                body += f"""
                <h3>2. 按规则统计</h3>
                <table border="1" cellspacing="0" cellpadding="5">
                    <tr>
                        <th>规则名称</th>
                        <th>状态</th>
                        <th>数量</th>
                    </tr>
                """
                
                for rule_name, status, count in rule_counts:
                    body += f"""
                    <tr>
                        <td>{rule_name}</td>
                        <td>{status}</td>
                        <td>{count}</td>
                    </tr>
                    """
                
                body += "</table>"
            
            # 添加按数据源统计的结果
            if source_counts:
                body += f"""
                <h3>3. 按数据源统计</h3>
                <table border="1" cellspacing="0" cellpadding="5">
                    <tr>
                        <th>数据源</th>
                        <th>状态</th>
                        <th>数量</th>
                    </tr>
                """
                
                for source_name, status, count in source_counts:
                    body += f"""
                    <tr>
                        <td>{source_name}</td>
                        <td>{status}</td>
                        <td>{count}</td>
                    </tr>
                    """
                
                body += "</table>"
            
            # 添加报告结尾
            body += f"""
                <p>请登录数据质量监控平台查看详细信息。</p>
                <p><a href="http://localhost:5000">数据质量监控平台</a></p>
                
                <p>此致，<br>数据质量监控系统</p>
            </body>
            </html>
            """
            
            # 发送邮件
            return self.send_email_alert(subject, body)
            
        except Exception as e:
            logger.error(f"发送每日汇总报告失败: {e}")
            return False
        finally:
            session.close()
    
    def update_alert_status(self, alert_id: int, status: str, session = None) -> QualityAlert:
        """更新告警状态
        
        Args:
            alert_id: 告警ID
            status: 新状态
            session: 数据库会话，如果为None则创建新会话
            
        Returns:
            QualityAlert: 更新后的告警对象
        """
        created_session = False
        if session is None:
            session = get_db_session()
            created_session = True
        
        try:
            # 获取告警
            alert = session.query(QualityAlert).get(alert_id)
            if not alert:
                raise ValueError(f"告警不存在: {alert_id}")
            
            # 更新状态
            alert.alert_status = status
            alert.updated_at = datetime.now()
            
            session.commit()
            
            logger.info(f"更新告警状态成功: {alert_id}, 新状态: {status}")
            return alert
            
        except Exception as e:
            session.rollback()
            logger.error(f"更新告警状态失败: {e}")
            raise
        finally:
            if created_session:
                session.close()
    
    def get_pending_alerts(self, limit: int = 100, session = None) -> List[QualityAlert]:
        """获取待处理的告警
        
        Args:
            limit: 返回的告警数量限制
            session: 数据库会话，如果为None则创建新会话
            
        Returns:
            List[QualityAlert]: 待处理的告警列表
        """
        created_session = False
        if session is None:
            session = get_db_session()
            created_session = True
        
        try:
            alerts = session.query(QualityAlert).filter_by(
                alert_status='unprocessed'
            ).order_by(
                QualityAlert.created_at.desc()
            ).limit(limit).all()
            
            return alerts
            
        finally:
            if created_session:
                session.close()
