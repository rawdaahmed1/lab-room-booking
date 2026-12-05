Feature: Log in
  As a student, teaching assistant or lab admin
  I want to log in with my account
  So that my bookings are kept under my name

  Scenario: Log in with the right password
    Given I am on the login page
    When I log in as "student1" with password "student123"
    Then I see "Welcome, Sara Ali!"

  Scenario: Wrong password is refused
    Given I am on the login page
    When I log in as "student1" with password "wrong"
    Then I see "Wrong username or password."
