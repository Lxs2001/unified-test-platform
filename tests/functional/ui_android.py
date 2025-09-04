 
#!/usr/bin/env python3
"""
Android UI功能测试模块
使用Appium进行Android应用的UI自动化测试
"""

import unittest
from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from typing import Dict, Any, List
import logging
import time

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class AndroidUITest(unittest.TestCase):
    """Android UI功能测试类"""
    
    def setUp(self):
        """测试前准备"""
        desired_caps = {
            'platformName': 'Android',
            'platformVersion': '11.0',
            'deviceName': 'Android Emulator',
            'app': '/path/to/your/app.apk',  # 替换为实际APK路径
            'automationName': 'UiAutomator2',
            'appPackage': 'com.example.app',  # 替换为实际包名
            'appActivity': 'com.example.app.MainActivity',  # 替换为实际Activity
            'autoGrantPermissions': True,
            'noReset': False,
            'newCommandTimeout': 300
        }
        
        try:
            self.driver = webdriver.Remote(
                'http://localhost:4723/wd/hub',
                desired_caps
            )
            self.driver.implicitly_wait(10)
            logger.info("Android驱动初始化成功")
        except Exception as e:
            logger.error(f"驱动初始化失败: {e}")
            raise
    
    def tearDown(self):
        """测试后清理"""
        if hasattr(self, 'driver'):
            self.driver.quit()
            logger.info("Android驱动已关闭")
    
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
    
    def test_app_launch(self):
        """测试应用启动"""
        # 检查主界面元素
        welcome_text = self.wait_for_element(
            AppiumBy.ID, 'com.example.app:id/welcome_text'
        )
        self.assertIsNotNone(welcome_text)
        self.assertEqual(welcome_text.text, 'Welcome to Example App')
        logger.info("应用启动测试通过")
    
    def test_login_functionality(self):
        """测试登录功能"""
        # 输入用户名
        username_field = self.wait_for_element(
            AppiumBy.ID, 'com.example.app:id/username_field'
        )
        username_field.send_keys('testuser')
        
        # 输入密码
        password_field = self.wait_for_element(
            AppiumBy.ID, 'com.example.app:id/password_field'
        )
        password_field.send_keys('testpass123')
        
        # 点击登录按钮
        login_button = self.wait_for_element_clickable(
            AppiumBy.ID, 'com.example.app:id/login_button'
        )
        login_button.click()
        
        # 验证登录成功
        success_message = self.wait_for_element(
            AppiumBy.ID, 'com.example.app:id/success_message',
            timeout=15
        )
        self.assertIn('Login successful', success_message.text)
        logger.info("登录功能测试通过")
    
    def test_navigation(self):
        """测试导航功能"""
        # 点击导航菜单
        menu_button = self.wait_for_element_clickable(
            AppiumBy.ID, 'com.example.app:id/menu_button'
        )
        menu_button.click()
        
        # 选择设置选项
        settings_option = self.wait_for_element_clickable(
            AppiumBy.ID, 'com.example.app:id/settings_option'
        )
        settings_option.click()
        
        # 验证进入设置页面
        settings_title = self.wait_for_element(
            AppiumBy.ID, 'com.example.app:id/settings_title'
        )
        self.assertEqual(settings_title.text, 'Settings')
        logger.info("导航功能测试通过")
    
    def test_form_submission(self):
        """测试表单提交功能"""
        # 进入表单页面
        form_tab = self.wait_for_element_clickable(
            AppiumBy.ID, 'com.example.app:id/form_tab'
        )
        form_tab.click()
        
        # 填写表单字段
        name_field = self.wait_for_element(
            AppiumBy.ID, 'com.example.app:id/name_field'
        )
        name_field.send_keys('Test User')
        
        email_field = self.wait_for_element(
            AppiumBy.ID, 'com.example.app:id/email_field'
        )
        email_field.send_keys('test@example.com')
        
        # 选择单选按钮
        option_radio = self.wait_for_element_clickable(
            AppiumBy.ID, 'com.example.app:id/option_radio'
        )
        option_radio.click()
        
        # 提交表单
        submit_button = self.wait_for_element_clickable(
            AppiumBy.ID, 'com.example.app:id/submit_button'
        )
        submit_button.click()
        
        # 验证提交成功
        success_toast = self.wait_for_element(
            AppiumBy.ID, 'com.example.app:id/success_toast'
        )
        self.assertIn('Form submitted successfully', success_toast.text)
        logger.info("表单提交测试通过")
    
    def test_list_scrolling(self):
        """测试列表滚动功能"""
        # 进入列表页面
        list_tab = self.wait_for_element_clickable(
            AppiumBy.ID, 'com.example.app:id/list_tab'
        )
        list_tab.click()
        
        # 滚动列表
        list_view = self.wait_for_element(
            AppiumBy.ID, 'com.example.app:id/list_view'
        )
        
        # 模拟滚动操作
        self.driver.swipe(500, 1500, 500, 500, 1000)
        
        # 检查是否能够找到底部的元素
        bottom_item = self.wait_for_element(
            AppiumBy.ID, 'com.example.app:id/item_20'
        )
        self.assertIsNotNone(bottom_item)
        logger.info("列表滚动测试通过")
    
    def test_image_loading(self):
        """测试图片加载功能"""
        # 进入图片页面
        images_tab = self.wait_for_element_clickable(
            AppiumBy.ID, 'com.example.app:id/images_tab'
        )
        images_tab.click()
        
        # 检查图片是否加载
        test_image = self.wait_for_element(
            AppiumBy.ID, 'com.example.app:id/test_image'
        )
        self.assertTrue(test_image.is_displayed())
        
        # 验证图片尺寸
        size = test_image.size
        self.assertGreater(size['width'], 0)
        self.assertGreater(size['height'], 0)
        logger.info("图片加载测试通过")
    
    def test_offline_functionality(self):
        """测试离线功能"""
        # 开启飞行模式模拟离线状态
        self.driver.set_network_connection(0)  # 飞行模式
        
        # 尝试执行某些操作
        try:
            refresh_button = self.wait_for_element_clickable(
                AppiumBy.ID, 'com.example.app:id/refresh_button'
            )
            refresh_button.click()
            
            # 检查离线提示
            offline_message = self.wait_for_element(
                AppiumBy.ID, 'com.example.app:id/offline_message'
            )
            self.assertIn('No internet connection', offline_message.text)
            
        finally:
            # 恢复网络连接
            self.driver.set_network_connection(6)  # 所有网络开启
        
        logger.info("离线功能测试通过")
    
    def test_app_performance(self):
        """测试应用性能"""
        start_time = time.time()
        
        # 执行一系列操作
        self.test_navigation()
        self.test_form_submission()
        self.test_list_scrolling()
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # 性能断言：总执行时间应小于30秒
        self.assertLess(execution_time, 30)
        logger.info(f"应用性能测试通过，执行时间: {execution_time:.2f}秒")

class ScreenOrientationTest(unittest.TestCase):
    """屏幕方向测试"""
    
    def setUp(self):
        self.setUp()  # 调用父类的setUp
    
    def test_orientation_change(self):
        """测试屏幕方向切换"""
        # 当前方向
        current_orientation = self.driver.orientation
        logger.info(f"当前屏幕方向: {current_orientation}")
        
        # 切换方向
        new_orientation = 'LANDSCAPE' if current_orientation == 'PORTRAIT' else 'PORTRAIT'
        self.driver.orientation = new_orientation
        
        # 验证方向切换
        self.assertEqual(self.driver.orientation, new_orientation)
        
        # 检查UI是否适应新方向
        main_container = self.wait_for_element(
            AppiumBy.ID, 'com.example.app:id/main_container'
        )
        self.assertTrue(main_container.is_displayed())
        
        logger.info(f"屏幕方向切换测试通过: {current_orientation} -> {new_orientation}")

if __name__ == "__main__":
    # 运行测试
    unittest.main(verbosity=2)