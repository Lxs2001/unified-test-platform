 
#!/usr/bin/env python3
"""
iOS UI功能测试模块
使用Appium进行iOS应用的UI自动化测试
"""

import unittest
from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from typing import Dict, Any
import logging
import time

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class iOSUITest(unittest.TestCase):
    """iOS UI功能测试类"""
    
    def setUp(self):
        """测试前准备"""
        desired_caps = {
            'platformName': 'iOS',
            'platformVersion': '15.0',
            'deviceName': 'iPhone 13',
            'app': '/path/to/your/app.app',  # 替换为实际APP路径
            'automationName': 'XCUITest',
            'bundleId': 'com.example.app',  # 替换为实际Bundle ID
            'udid': 'DEVICE_UDID',  # 替换为实际设备UDID
            'xcodeOrgId': 'YOUR_ORG_ID',  # 替换为实际组织ID
            'xcodeSigningId': 'iPhone Developer',
            'noReset': False,
            'newCommandTimeout': 300
        }
        
        try:
            self.driver = webdriver.Remote(
                'http://localhost:4723/wd/hub',
                desired_caps
            )
            self.driver.implicitly_wait(10)
            logger.info("iOS驱动初始化成功")
        except Exception as e:
            logger.error(f"驱动初始化失败: {e}")
            raise
    
    def tearDown(self):
        """测试后清理"""
        if hasattr(self, 'driver'):
            self.driver.quit()
            logger.info("iOS驱动已关闭")
    
    def wait_for_element(self, by: str, value: str, timeout: int = 10):
        """等待元素出现"""
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )
    
    def wait_for_element_clickable(self, by: str, value: str, timeout: int = 10):
        """等待元素可点击"""
        return WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable((by, value))
        )
    
    def test_ios_app_launch(self):
        """测试iOS应用启动"""
        # 检查应用是否成功启动
        welcome_label = self.wait_for_element(
            AppiumBy.ACCESSIBILITY_ID, 'welcomeLabel'
        )
        self.assertIsNotNone(welcome_label)
        self.assertEqual(welcome_label.text, 'Welcome to iOS App')
        logger.info("iOS应用启动测试通过")
    
    def test_ios_login_functionality(self):
        """测试iOS登录功能"""
        # 输入用户名
        username_field = self.wait_for_element(
            AppiumBy.ACCESSIBILITY_ID, 'usernameTextField'
        )
        username_field.send_keys('testuser')
        
        # 输入密码
        password_field = self.wait_for_element(
            AppiumBy.ACCESSIBILITY_ID, 'passwordTextField'
        )
        password_field.send_keys('testpass123')
        
        # 点击登录按钮
        login_button = self.wait_for_element_clickable(
            AppiumBy.ACCESSIBILITY_ID, 'loginButton'
        )
        login_button.click()
        
        # 验证登录成功
        dashboard_title = self.wait_for_element(
            AppiumBy.ACCESSIBILITY_ID, 'dashboardTitle',
            timeout=15
        )
        self.assertIn('Dashboard', dashboard_title.text)
        logger.info("iOS登录功能测试通过")
    
    def test_ios_tab_navigation(self):
        """测试iOS标签页导航"""
        # 切换到第二个标签页
        second_tab = self.wait_for_element_clickable(
            AppiumBy.ACCESSIBILITY_ID, 'secondTab'
        )
        second_tab.click()
        
        # 验证切换到正确页面
        second_tab_content = self.wait_for_element(
            AppiumBy.ACCESSIBILITY_ID, 'secondTabContent'
        )
        self.assertTrue(second_tab_content.is_displayed())
        logger.info("iOS标签页导航测试通过")
    
    def test_ios_table_view(self):
        """测试iOS表格视图"""
        # 滚动表格
        table_view = self.wait_for_element(
            AppiumBy.CLASS_NAME, 'XCUIElementTypeTable'
        )
        
        # 使用Appium的滚动方法
        self.driver.execute_script('mobile: scroll', {
            'direction': 'down',
            'element': table_view.id
        })
        
        # 检查底部单元格
        bottom_cell = self.wait_for_element(
            AppiumBy.ACCESSIBILITY_ID, 'cell_20'
        )
        self.assertIsNotNone(bottom_cell)
        logger.info("iOS表格视图测试通过")
    
    def test_ios_alert_handling(self):
        """测试iOS弹窗处理"""
        # 触发弹窗的按钮
        show_alert_button = self.wait_for_element_clickable(
            AppiumBy.ACCESSIBILITY_ID, 'showAlertButton'
        )
        show_alert_button.click()
        
        # 处理弹窗
        alert = self.wait_for_element(
            AppiumBy.CLASS_NAME, 'XCUIElementTypeAlert',
            timeout=5
        )
        self.assertIsNotNone(alert)
        
        # 点击弹窗上的按钮
        alert_buttons = alert.find_elements(AppiumBy.CLASS_NAME, 'XCUIElementTypeButton')
        if alert_buttons:
            alert_buttons[0].click()  # 点击第一个按钮（通常是OK）
        
        logger.info("iOS弹窗处理测试通过")
    
    def test_ios_date_picker(self):
        """测试iOS日期选择器"""
        # 找到日期选择器
        date_picker = self.wait_for_element(
            AppiumBy.CLASS_NAME, 'XCUIElementTypeDatePicker'
        )
        
        # 设置日期（示例）
        self.driver.execute_script('mobile: setDate', {
            'element': date_picker.id,
            'date': '2024-12-25'
        })
        
        logger.info("iOS日期选择器测试通过")
    
    def test_ios_switch_control(self):
        """测试iOS开关控件"""
        # 找到开关控件
        toggle_switch = self.wait_for_element(
            AppiumBy.ACCESSIBILITY_ID, 'notificationToggle'
        )
        
        # 获取当前状态
        initial_value = toggle_switch.get_attribute('value')
        
        # 切换状态
        toggle_switch.click()
        
        # 验证状态改变
        new_value = toggle_switch.get_attribute('value')
        self.assertNotEqual(initial_value, new_value)
        logger.info("iOS开关控件测试通过")
    
    def test_ios_text_field_editing(self):
        """测试iOS文本编辑功能"""
        # 找到文本字段
        text_field = self.wait_for_element(
            AppiumBy.ACCESSIBILITY_ID, 'editableTextField'
        )
        
        # 清空原有文本
        text_field.clear()
        
        # 输入新文本
        test_text = 'Hello iOS Automation!'
        text_field.send_keys(test_text)
        
        # 验证文本输入
        self.assertEqual(text_field.get_attribute('value'), test_text)
        logger.info("iOS文本编辑功能测试通过")
    
    def test_ios_gestures(self):
        """测试iOS手势操作"""
        # 找到可滑动的元素
        swipe_element = self.wait_for_element(
            AppiumBy.ACCESSIBILITY_ID, 'swipeableElement'
        )
        
        # 执行滑动手势
        self.driver.execute_script('mobile: swipe', {
            'direction': 'left',
            'element': swipe_element.id
        })
        
        logger.info("iOS手势操作测试通过")
    
    def test_ios_app_background(self):
        """测试iOS应用后台运行"""
        # 将应用放到后台
        self.driver.background_app(5)  # 后台运行5秒
        
        # 将应用带回前台
        self.driver.activate_app('com.example.app')  # 替换为实际Bundle ID
        
        # 验证应用恢复正常
        welcome_label = self.wait_for_element(
            AppiumBy.ACCESSIBILITY_ID, 'welcomeLabel',
            timeout=10
        )
        self.assertIsNotNone(welcome_label)
        logger.info("iOS应用后台运行测试通过")

class iOSAccessibilityTest(unittest.TestCase):
    """iOS无障碍功能测试"""
    
    def setUp(self):
        self.setUp()  # 调用父类的setUp
    
    def test_accessibility_labels(self):
        """测试无障碍标签"""
        # 检查所有重要元素都有无障碍标签
        important_elements = [
            'loginButton', 'usernameTextField', 'passwordTextField',
            'mainMenu', 'submitButton'
        ]
        
        for element_id in important_elements:
            element = self.wait_for_element(
                AppiumBy.ACCESSIBILITY_ID, element_id
            )
            self.assertTrue(element.is_displayed())
            logger.info(f"无障碍元素检查通过: {element_id}")

class iOSPerformanceTest(unittest.TestCase):
    """iOS性能测试"""
    
    def setUp(self):
        self.setUp()  # 调用父类的setUp
    
    def test_app_launch_time(self):
        """测试应用启动时间"""
        start_time = time.time()
        
        # 重启应用
        self.driver.close_app()
        self.driver.launch_app()
        
        # 等待应用完全启动
        self.wait_for_element(
            AppiumBy.ACCESSIBILITY_ID, 'welcomeLabel',
            timeout=15
        )
        
        end_time = time.time()
        launch_time = end_time - start_time
        
        # 启动时间应小于5秒
        self.assertLess(launch_time, 5)
        logger.info(f"应用启动时间测试通过: {launch_time:.2f}秒")

if __name__ == "__main__":
    # 运行测试
    unittest.main(verbosity=2)