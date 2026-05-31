import unittest
import time
import random
import string
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

class TestBuggyCarsRating(unittest.TestCase):

    def setUp(self):
        self.driver = webdriver.Chrome()
        self.driver.get("https://buggy.justtestit.org/")
        self.driver.maximize_window()
        self.wait = WebDriverWait(self.driver, 10)

    def tearDown(self):
        self.driver.quit()

    def generate_random_username(self):
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        
    def helper_login(self, username, password):
        self.wait.until(EC.presence_of_element_located((By.NAME, "login"))).send_keys(username)
        self.driver.find_element(By.NAME, "password").send_keys(password)
        self.driver.find_element(By.XPATH, "//button[text()='Login']").click()


    # regis login logout
    # daftar akun +
    def test_register_valid_data(self):
        self.driver.find_element(By.LINK_TEXT, "Register").click()
        
        unique_username = "Kzr" + self.generate_random_username()
        self.wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys(unique_username)
        self.driver.find_element(By.ID, "firstName").send_keys("Kzr")
        self.driver.find_element(By.ID, "lastName").send_keys("Static")
        self.driver.find_element(By.ID, "password").send_keys("7KzR735354@")
        self.driver.find_element(By.ID, "confirmPassword").send_keys("7KzR735354@")
        
        self.driver.find_element(By.XPATH, "//button[text()='Register']").click()
        
        success_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".result.alert.alert-success"))).text
        self.assertIn("Registration is successful", success_msg)

    # gagal daftar, beda confirm pw -
    def test_register_password_mismatch(self):
        self.driver.find_element(By.LINK_TEXT, "Register").click()
        
        self.wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys("Kzr" + self.generate_random_username())
        self.driver.find_element(By.ID, "firstName").send_keys("Kzr")
        self.driver.find_element(By.ID, "lastName").send_keys("Static")
        self.driver.find_element(By.ID, "password").send_keys("7KzR735354@")
        self.driver.find_element(By.ID, "confirmPassword").send_keys("Masuk123@")
        
        error_msg = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//div[contains(text(), 'Passwords do not match')]"))).text
        self.assertEqual("Passwords do not match", error_msg)

    # tidak isi usn, tombol regis mati -
    def test_register_incomplete_form(self):
        self.driver.find_element(By.LINK_TEXT, "Register").click()
        
        self.wait.until(EC.presence_of_element_located((By.ID, "firstName"))).send_keys("Kzr")
        self.driver.find_element(By.ID, "lastName").send_keys("Static")
        self.driver.find_element(By.ID, "password").send_keys("7KzR735354@")
        self.driver.find_element(By.ID, "confirmPassword").send_keys("7KzR735354@")
        
        register_btn = self.driver.find_element(By.XPATH, "//button[text()='Register']")
        self.assertFalse(register_btn.is_enabled(), "Tombol Register harusnya mati (disabled) jika form tidak lengkap")

    # daftar ditolak karena usn sudah ada -
    def test_register_existing_username(self):
        self.driver.find_element(By.LINK_TEXT, "Register").click()
        
        self.wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys("Kzrstatic")
        self.driver.find_element(By.ID, "firstName").send_keys("Budi")
        self.driver.find_element(By.ID, "lastName").send_keys("Tester")
        self.driver.find_element(By.ID, "password").send_keys("Password@123")
        self.driver.find_element(By.ID, "confirmPassword").send_keys("Password@123")
        self.driver.find_element(By.XPATH, "//button[text()='Register']").click()
        
        error_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".result.alert.alert-danger"))).text
        self.assertIn("UsernameExistsException", error_msg)

    # daftar ditolak karena pw tidak sesuai ketentuan/lemah -
    def test_register_weak_password(self):
        self.driver.find_element(By.LINK_TEXT, "Register").click()
        
        self.wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys("User" + self.generate_random_username())
        self.driver.find_element(By.ID, "firstName").send_keys("Budi")
        self.driver.find_element(By.ID, "lastName").send_keys("Tester")
        self.driver.find_element(By.ID, "password").send_keys("lemah") 
        self.driver.find_element(By.ID, "confirmPassword").send_keys("lemah")
        self.driver.find_element(By.XPATH, "//button[text()='Register']").click()
        
        error_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".result.alert.alert-danger"))).text
        self.assertTrue(len(error_msg) > 0)

    # login +
    def test_login_valid_credentials(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        logout_btn = self.wait.until(EC.visibility_of_element_located((By.LINK_TEXT, "Logout")))
        self.assertTrue(logout_btn.is_displayed())

    # login pw salah -
    def test_login_invalid_password(self):
        self.helper_login("Kzrstatic", "SalahPassword123@")
        error_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "span.label-warning"))).text
        self.assertIn("Invalid username/password", error_msg)

    # login dengan akun blm terdaftar -
    def test_login_unregistered_user(self):
        self.helper_login("AkunHantu999", "Password@123")
        error_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "span.label-warning"))).text
        self.assertIn("Invalid username/password", error_msg)

    # login dengan usn dengan kapital yang berbeda dari aslinya -
    def test_login_case_sensitive(self):
        self.helper_login("KZRSTATIC", "7KzR735354@") 
        error_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "span.label-warning"))).text
        self.assertIn("Invalid username/password", error_msg)

    # logout +
    def test_logout(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Logout"))).click()
        login_btn = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//button[text()='Login']")))
        self.assertTrue(login_btn.is_displayed())


    # profil user
    # masuk halaman profil +
    def test_profile_access(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Profile"))).click()
        first_name_field = self.wait.until(EC.visibility_of_element_located((By.ID, "firstName")))
        self.assertTrue(first_name_field.is_displayed())

    # update firstname +
    def test_profile_update_firstname(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Profile"))).click()
        
        self.wait.until(EC.visibility_of_element_located((By.ID, "currentPassword"))).clear()
        self.driver.find_element(By.ID, "newPassword").clear()
        self.driver.find_element(By.ID, "newPasswordConfirmation").clear()

        first_name_field = self.wait.until(EC.visibility_of_element_located((By.ID, "firstName")))
        first_name_field.clear() 
        first_name_field.send_keys("Kzrthenics") 
        
        self.driver.find_element(By.XPATH, "//button[text()='Save']").click()
        success_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".result.alert.alert-success"))).text
        self.assertIn("The profile has been saved successful", success_msg)

    # upate umur dengn input angka +
    def test_profile_update_age_valid(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Profile"))).click()
        
        self.wait.until(EC.visibility_of_element_located((By.ID, "currentPassword"))).clear()
        self.driver.find_element(By.ID, "newPassword").clear()
        self.driver.find_element(By.ID, "newPasswordConfirmation").clear()

        age_field = self.wait.until(EC.visibility_of_element_located((By.ID, "age")))
        age_field.clear()
        age_field.send_keys("21")
        
        self.driver.find_element(By.XPATH, "//button[text()='Save']").click()
        success_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".result.alert.alert-success"))).text
        self.assertIn("The profile has been saved successful", success_msg)

    # update data gender +
    def test_profile_update_gender(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Profile"))).click()
        self.wait.until(EC.visibility_of_element_located((By.ID, "currentPassword"))).clear()
        
        gender_field = self.driver.find_element(By.ID, "gender")
        gender_field.clear()
        gender_field.send_keys("Male")
        self.driver.find_element(By.XPATH, "//button[text()='Save']").click()
        
        success_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".result.alert.alert-success"))).text
        self.assertIn("The profile has been saved successful", success_msg)

    # update nomor hp +
    def test_profile_update_phone(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Profile"))).click()
        self.wait.until(EC.visibility_of_element_located((By.ID, "currentPassword"))).clear()
        
        phone_field = self.driver.find_element(By.ID, "phone")
        phone_field.clear()
        phone_field.send_keys("08123456789")
        self.driver.find_element(By.XPATH, "//button[text()='Save']").click()
        
        success_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".result.alert.alert-success"))).text
        self.assertIn("The profile has been saved successful", success_msg)

    # update alamat +
    def test_profile_update_address(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Profile"))).click()
        self.wait.until(EC.visibility_of_element_located((By.ID, "currentPassword"))).clear()
        
        addr_field = self.driver.find_element(By.ID, "address")
        addr_field.clear()
        addr_field.send_keys("ULM No. 100")
        self.driver.find_element(By.XPATH, "//button[text()='Save']").click()
        
        success_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".result.alert.alert-success"))).text
        self.assertIn("The profile has been saved successful", success_msg)

    # update hobby dengn dropdown +
    def test_profile_update_hobby(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Profile"))).click()
        self.wait.until(EC.visibility_of_element_located((By.ID, "currentPassword"))).clear()
        
        hobby_field = self.driver.find_element(By.ID, "hobby")
        hobby_field.send_keys("Jogging") 
        self.driver.find_element(By.XPATH, "//button[text()='Save']").click()
        
        success_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".result.alert.alert-success"))).text
        self.assertIn("The profile has been saved successful", success_msg)

    # update umur dengan huruf +
    def test_profile_update_age_easter_egg(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Profile"))).click()
        
        self.wait.until(EC.visibility_of_element_located((By.ID, "currentPassword"))).clear()
        self.driver.find_element(By.ID, "newPassword").clear()
        self.driver.find_element(By.ID, "newPasswordConfirmation").clear()

        age_field = self.wait.until(EC.visibility_of_element_located((By.ID, "age")))
        age_field.clear()
        age_field.send_keys("Dua Puluh")
        
        self.driver.find_element(By.XPATH, "//button[text()='Save']").click()
        easter_egg_element = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Get a candy ;)')]")))
        self.assertEqual("Get a candy ;)", easter_egg_element.text)

    # update profil tanpa lastname -
    def test_profile_empty_lastname(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Profile"))).click()
        
        last_name_field = self.wait.until(EC.visibility_of_element_located((By.ID, "lastName")))
        last_name_field.send_keys(Keys.CONTROL + "a")
        last_name_field.send_keys(Keys.BACKSPACE)
        
        self.driver.find_element(By.ID, "firstName").click()
        
        error_element = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Last Name is required')]")))
        self.assertEqual("Last Name is required", error_element.text)

    # ganti pw tanpa ketik current pw -
    def test_profile_change_password_no_current(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Profile"))).click()
        
        self.wait.until(EC.visibility_of_element_located((By.ID, "currentPassword"))).clear()
        self.wait.until(EC.visibility_of_element_located((By.ID, "newPassword"))).send_keys("Masok123@")
        self.driver.find_element(By.ID, "newPasswordConfirmation").send_keys("Masok123@")
        
        self.driver.find_element(By.XPATH, "//button[text()='Save']").click()
        error_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".result"))).text
        self.assertNotIn("successful", error_msg.lower())

    # ganti pw tapi beda di confir pwnya -
    def test_profile_change_password_mismatch(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Profile"))).click()
        
        current_pw = self.wait.until(EC.visibility_of_element_located((By.ID, "currentPassword")))
        current_pw.clear()
        current_pw.send_keys("7KzR735354@")
        
        self.driver.find_element(By.ID, "newPassword").send_keys("Masuk123@")
        self.driver.find_element(By.ID, "newPasswordConfirmation").send_keys("Masuk11123@") 
        
        error_element = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//div[contains(text(), 'Passwords do not match')]")))
        self.assertEqual("Passwords do not match", error_element.text)

    # tombol save mati karena new pw diisi tapi confirmnya kosong -
    def test_profile_empty_confirm_password(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Profile"))).click()
        self.wait.until(EC.visibility_of_element_located((By.ID, "currentPassword"))).clear()
        
        self.driver.find_element(By.ID, "newPassword").send_keys("PasswordBaru123@")
        self.driver.find_element(By.ID, "newPasswordConfirmation").clear() 
        
        save_btn = self.driver.find_element(By.XPATH, "//button[text()='Save']")
        self.assertFalse(save_btn.is_enabled(), "Tombol Save harus mati jika Konfirmasi Password kosong")

    # ganti pw tapi salah ketik current pw -
    def test_profile_wrong_current_password(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Profile"))).click()
        
        curr_pw = self.wait.until(EC.visibility_of_element_located((By.ID, "currentPassword")))
        curr_pw.clear()
        curr_pw.send_keys("SalahLama123@") 
        
        self.driver.find_element(By.ID, "newPassword").send_keys("PasswordBaru123@")
        self.driver.find_element(By.ID, "newPasswordConfirmation").send_keys("PasswordBaru123@")
        
        self.driver.find_element(By.XPATH, "//button[text()='Save']").click()
        error_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".result"))).text
        self.assertNotIn("successful", error_msg.lower())

    # gagal update pw karena sandi lemah -
    def test_profile_update_password_too_short(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Profile"))).click()
        
        current_pw = self.wait.until(EC.visibility_of_element_located((By.ID, "currentPassword")))
        current_pw.clear()
        current_pw.send_keys("7KzR735354@")
        
        self.driver.find_element(By.ID, "newPassword").send_keys("123") 
        self.driver.find_element(By.ID, "newPasswordConfirmation").send_keys("123")
        
        self.driver.find_element(By.XPATH, "//button[text()='Save']").click()
        error_msg = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".result"))).text
        self.assertNotIn("successful", error_msg.lower())

    # akses profil dengn url tanpa login -
    def test_security_bypass_profile(self):
        self.driver.get("https://buggy.justtestit.org/profile")
        forms = self.driver.find_elements(By.ID, "firstName")
        self.assertEqual(len(forms), 0, "Form profil tidak boleh muncul jika belum login")


    # navigasi dan dashboard
    # logo buggy balik ke dashboard +
    def test_nav_buggy_logo(self):
        self.driver.find_element(By.LINK_TEXT, "Register").click() 
        self.driver.find_element(By.CLASS_NAME, "navbar-brand").click() 
        home_element = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Popular Make')]")))
        self.assertTrue(home_element.is_displayed())

    # header buggy rating tetep ada walupun di regiter +
    def test_nav_header_text(self):
        self.driver.find_element(By.LINK_TEXT, "Register").click()
        header = self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "navbar-brand"))).text
        self.assertEqual("Buggy Rating", header)

    # akses halaman popular make +
    def test_nav_popular_make(self):
        make_link = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href^='/make/']")))
        make_link.click()
        table = self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "cars")))
        self.assertTrue(table.is_displayed())

    # akses halaman pupular model +
    def test_nav_popular_model(self):
        model_link = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href^='/model/']")))
        model_link.click()
        spec = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Specification')]")))
        self.assertTrue(spec.is_displayed())

    # halaman overall rating +
    def test_nav_overall_rating(self):
        overall_link = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href^='/overall']")))
        overall_link.click()
        table = self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "cars")))
        self.assertTrue(table.is_displayed())

    # perpindahan halaman pada oevrall reting +
    def test_nav_pagination(self):
        overall_link = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href^='/overall']")))
        overall_link.click()
        self.wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "cars")))
        
        first_car_page_1 = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//tbody/tr[1]/td[3]"))).text
        next_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), '»')]")))
        next_btn.click()
        time.sleep(2) 
        
        first_car_page_new = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//tbody/tr[1]/td[3]"))).text
        self.assertNotEqual(first_car_page_1, first_car_page_new, "Pindah halaman gagal, data mobil tidak berubah!")

    # klik gambar +
    def test_nav_click_car_image(self):
        model_img = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href^='/model/'] img")))
        model_img.click()
        spec = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Specification')]")))
        self.assertTrue(spec.is_displayed())

    # sepsifikasi mobil engine +
    def test_dashboard_spec_engine(self):
        model_link = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href^='/model/']")))
        model_link.click()
        engine_label = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Engine')]")))
        self.assertTrue(engine_label.is_displayed())

    # spesifikasi mobil max speed +
    def test_dashboard_spec_maxspeed(self):
        model_link = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href^='/model/']")))
        model_link.click()
        speed_label = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Max Speed')]")))
        self.assertTrue(speed_label.is_displayed())

    # tidak menampilkan tabel spesifikasi untuk model yang tidak ada (akses dengan URL model fiktif) -
    def test_security_invalid_model_url(self):
        self.driver.get("https://buggy.justtestit.org/model/9999999999")
        specs = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'Specification')]")
        self.assertEqual(len(specs), 0, "Tabel spesifikasi tidak boleh muncul untuk model fiktif")


    # vote dan komen
    # menguji sistem menerima interaksi Vote dan Komentar
    def test_interact_vote_and_comment_positive(self):
        self.driver.find_element(By.LINK_TEXT, "Register").click()
        unique_user = "voter" + self.generate_random_username()
        self.wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys(unique_user)
        self.driver.find_element(By.ID, "firstName").send_keys("Kzr")
        self.driver.find_element(By.ID, "lastName").send_keys("Auto")
        self.driver.find_element(By.ID, "password").send_keys("TestVote123@")
        self.driver.find_element(By.ID, "confirmPassword").send_keys("TestVote123@")
        self.driver.find_element(By.XPATH, "//button[text()='Register']").click()
        self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".result.alert.alert-success")))

        self.helper_login(unique_user, "TestVote123@")
        self.wait.until(EC.visibility_of_element_located((By.LINK_TEXT, "Logout")))

        self.driver.find_element(By.CLASS_NAME, "navbar-brand").click()
        model_link = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href^='/model/']")))
        model_link.click()

        comment_box = self.wait.until(EC.visibility_of_element_located((By.ID, "comment")))
        comment_box.send_keys("Testing Automation Kzrstatic!")
        
        vote_btn = self.driver.find_element(By.XPATH, "//button[text()='Vote!']")
        vote_btn.click()

        success_vote = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Thank you for your vote!')]")))
        self.assertTrue(success_vote.is_displayed())
        
        comment_text = self.wait.until(EC.visibility_of_element_located((By.XPATH, "//td[contains(text(), 'Testing Automation Kzrstatic!')]")))
        self.assertTrue(comment_text.is_displayed())

    # tidak bisa vote tanpa login -
    def test_interact_vote_without_login(self):
        model_link = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href^='/model/']")))
        model_link.click()
        self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Specification')]")))
        
        warning_msg = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'You need to be logged in')]")
        self.assertTrue(len(warning_msg) > 0, "Sistem harus meminta login untuk vote")

    # komen tidak tampil saat blm login -
    def test_interact_comment_without_login(self):
        model_link = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href^='/model/']")))
        model_link.click()
        self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Specification')]")))
        
        comment_boxes = self.driver.find_elements(By.ID, "comment")
        self.assertEqual(len(comment_boxes), 0, "Kolom komentar tidak boleh muncul jika belum login")

    # vote 1x per akun per mobil -
    def test_interact_vote_negative_already_voted(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        model_link = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href^='/model/']")))
        model_link.click()
        self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Specification')]")))
        
        vote_buttons = self.driver.find_elements(By.XPATH, "//button[text()='Vote!']")
        self.assertEqual(len(vote_buttons), 0, "Tombol vote tidak boleh ada lagi jika sudah pernah vote")

    # tidak bisa komen saat sudah vote -
    def test_interact_comment_negative_already_voted(self):
        self.helper_login("Kzrstatic", "7KzR735354@")
        model_link = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href^='/model/']")))
        model_link.click()
        self.wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Specification')]")))
        
        comment_boxes = self.driver.find_elements(By.ID, "comment")
        self.assertEqual(len(comment_boxes), 0, "Kolom komentar tidak tersedia karena sudah pernah melakukan vote")

if __name__ == "__main__":
    unittest.main()