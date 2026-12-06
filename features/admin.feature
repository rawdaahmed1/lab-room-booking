Feature: Lab admin control
  As the lab admin
  I want to block slots for lectures and keep students out of the admin pages
  So that lectures always get their lab and only staff change the catalogue

  Scenario: A student cannot open the admin page
    Given I am on the login page
    And I log in as "student1" with password "student123"
    When I open "/admin/"
    Then I see "Only the lab admin can open that page."

  Scenario: A slot blocked by the lab admin cannot be booked
    Given I am signed in as "student1"
    And the lab admin has blocked "Project Room 1" on Thursday from "09:00" to "11:00" for "Lecture"
    When I book "Project Room 1" on Thursday from "10:00" to "11:00"
    Then the booking is refused with "Project Room 1 is unavailable from 09:00 to 11:00 (Lecture)"
