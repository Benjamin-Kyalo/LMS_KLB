"""Add the managed application content tree and public pricing page.

The snapshots are frozen here on purpose. Later edits to app_content.py or
site_content.py must not rewrite the meaning of a migration that has already
been applied. The backup record allows an exact reversal without guessing.
"""
from copy import deepcopy

from django.db import migrations

BACKUP_KEY = "public_before_app_pages_and_pricing"

APP_PAGES_SNAPSHOT = {'auth': {'signIn': {'heading': 'Welcome back.',
                     'supporting': 'Your classroom, learning resources and school activities are '
                                   'just a sign-in away.',
                     'usernameLabel': 'Email address or username',
                     'passwordLabel': 'Password',
                     'rememberLabel': 'Remember me',
                     'submitLabel': 'Sign In',
                     'forgotLabel': 'Forgot Password?',
                     'newUser': 'New to KLB Elimu? Your school administrator can help you get '
                                'access to the platform.'},
          'forgotPassword': {'heading': "Let's get you back into your account.",
                             'content': 'Enter the email address associated with your account. We '
                                        'will send instructions to help you reset your password.',
                             'submitLabel': 'Send Reset Instructions',
                             'confirmation': 'Password reset instructions have been sent to the '
                                             'registered email address, if an account matches the '
                                             'details provided.'},
          'resetPassword': {'heading': 'Choose a new password.',
                            'content': 'Create a password that is difficult to guess but easy for '
                                       'you to remember. Avoid using passwords you already use '
                                       'elsewhere.',
                            'passwordLabel': 'New password',
                            'confirmLabel': 'Confirm new password',
                            'submitLabel': 'Update Password',
                            'success': 'Your password has been updated. You can now sign in using '
                                       'your new credentials.'},
          'invitation': {'heading': 'Your learning space is ready.',
                         'content': 'You have been invited to join KLB Elimu. Complete your '
                                    'account setup to access the resources and activities made '
                                    'available to you.',
                         'submitLabel': 'Activate Account'},
          'pendingApproval': {'heading': 'Your school registration is being reviewed.',
                              'content': 'Thank you for registering with KLB Elimu. Your details '
                                         'have been received and are awaiting review. We will '
                                         'notify your registered contact when a decision has been '
                                         'made.'},
          'accessDenied': {'heading': 'This area is not available to your account.',
                           'content': 'Your current account permissions do not allow access to '
                                      'this page. Contact your school administrator if you believe '
                                      'you should have access.',
                           'submitLabel': 'Return to Dashboard'}},
 'menus': {'klbAdmin': ['Overview',
                        'Dashboard',
                        'Platform',
                        'Schools',
                        'Users',
                        'Roles and Permissions',
                        'Curriculum Management',
                        'Educational Content',
                        'Digital Library',
                        'Learning Resources',
                        'Content Categories',
                        'Publishing Approvals',
                        'Commercial',
                        'Subscription Packages',
                        'School Subscriptions',
                        'Transactions',
                        'Payment Records',
                        'Operations',
                        'Support Centre',
                        'Announcements',
                        'Reports and Analytics',
                        'System Administration',
                        'Audit Logs',
                        'Security',
                        'Backup and Recovery',
                        'Settings'],
           'schoolAdmin': ['My School',
                           'Dashboard',
                           'School Profile',
                           'Academic Setup',
                           'Academic Calendar',
                           'People',
                           'Learners',
                           'Teachers',
                           'Parents and Guardians',
                           'Academic Organisation',
                           'Classes and Streams',
                           'Learning Areas',
                           'Teacher Assignments',
                           'School Activities',
                           'Attendance',
                           'Assessments',
                           'Academic Reports',
                           'Announcements',
                           'Learning Resources',
                           'Digital Library',
                           'School Learning Materials',
                           'Account',
                           'Subscription',
                           'Support',
                           'Settings'],
           'teacher': ['My Dashboard',
                       'My Classes',
                       'My Learners',
                       'Lesson Planner',
                       'Learning Materials',
                       'Assignments',
                       'Assessments',
                       'Question Bank',
                       'Gradebook',
                       'Attendance',
                       'Learner Progress',
                       'Class Announcements',
                       'My Profile'],
           'learner': ['My Dashboard',
                       'My Learning Areas',
                       'My Lessons',
                       'My Assignments',
                       'My Assessments',
                       'My Results',
                       'Digital Library',
                       'My Downloads',
                       'My Notifications',
                       'My Profile'],
           'parent': ['My Dashboard',
                      'My Children',
                      'Attendance',
                      'Learning Progress',
                      'Assessment Reports',
                      'School Announcements',
                      'Messages',
                      'My Account']},
 'dashboards': {'klbAdmin': {'title': 'KLB Administration',
                             'welcome': 'Good morning, [First Name].',
                             'intro': 'Here is an overview of what is happening across KLB Elimu. '
                                      'Review new school registrations, follow platform activity '
                                      'and keep an eye on the resources and services that need '
                                      'attention.',
                             'subIntro': 'One place to oversee the platform, support schools and '
                                         'manage the resources that keep learning moving.',
                             'cards': ['Registered Schools',
                                       'Active Schools',
                                       'Pending School Approvals',
                                       'Registered Teachers',
                                       'Registered Learners',
                                       'Published Learning Resources',
                                       'Active Subscriptions',
                                       'Open Support Requests'],
                             'sections': [{'title': 'Recently registered schools',
                                           'copy': 'Keep track of institutions that have recently '
                                                   'requested access to KLB Elimu.'},
                                          {'title': 'Needs your attention',
                                           'copy': 'A practical list of outstanding activities, '
                                                   'including: Schools awaiting verification. '
                                                   'Expiring subscriptions. Unpublished learning '
                                                   'content. Unresolved support requests. Failed '
                                                   'notification deliveries.'},
                                          {'title': 'Platform activity',
                                           'copy': 'See important recent actions performed by '
                                                   'platform administrators and school users.'},
                                          {'title': 'Resource performance',
                                           'copy': 'Understand which learning materials are being '
                                                   'accessed most frequently and which categories '
                                                   'are receiving less attention.'}],
                             'tableColumns': ['School name',
                                              'School reference',
                                              'Education level',
                                              'County',
                                              'Date registered',
                                              'Registration status',
                                              'Action']},
                'schoolAdmin': {'title': 'School Dashboard',
                                'welcome': 'Welcome to [School Name], [First Name].',
                                'intro': "Your school's learning activities, people and academic "
                                         'records are brought together here. Take a look at what '
                                         'is happening today and attend to anything that needs '
                                         'your attention.',
                                'subIntro': 'A well-organised school creates more room for '
                                            'meaningful learning.',
                                'cards': ['Total Learners',
                                          'Active Teachers',
                                          'Classes and Streams',
                                          "Today's Attendance",
                                          'Pending Assessments',
                                          'Active Parent Accounts'],
                                'sections': [{'title': "Today's Overview",
                                              'copy': "A quick view of today's school activity, "
                                                      'from learner attendance to important '
                                                      'academic tasks.'},
                                             {'title': 'Items Requiring Attention',
                                              'copy': 'A few things may need your attention. '
                                                      'Review incomplete registrations, missing '
                                                      'learner information, pending teacher '
                                                      'assignments and other outstanding school '
                                                      'activities.'},
                                             {'title': 'Academic Activity',
                                              'copy': 'See the learning activities taking place '
                                                      'across your school.'},
                                             {'title': 'Recent Updates',
                                              'copy': 'Stay informed about recently added '
                                                      'learners, updated class assignments, '
                                                      'teacher activity and school '
                                                      'announcements.'}]},
                'teacher': {'title': 'My Teaching Space',
                            'welcome': 'Good morning, [Teacher Name].',
                            'intro': "Your classes are ready. Take a look at today's lessons, "
                                     'pending assignments and learner activities before you get '
                                     'started.',
                            'subIntro': 'Every learner arrives with questions. Your teaching helps '
                                        'them find the answers.',
                            'cards': ['My Classes',
                                      'My Learning Areas',
                                      "Today's Lessons",
                                      'Pending Assignments',
                                      'Assessments to Mark',
                                      'Learners I Teach'],
                            'sections': [{'title': "Today's Teaching Schedule",
                                          'copy': 'See your assigned classes and learning sessions '
                                                  'for today.'},
                                         {'title': 'To Do',
                                          'copy': 'Keep track of work that needs your attention, '
                                                  'including assignments awaiting marking and '
                                                  'upcoming learning activities.'},
                                         {'title': 'Recently Updated Resources',
                                          'copy': 'Return to the books, notes and materials you '
                                                  'have recently used in your lessons.'},
                                         {'title': 'Learners Needing Attention',
                                          'copy': 'Review available learning and participation '
                                                  'indicators to identify learners who may benefit '
                                                  'from further explanation or support. Only show '
                                                  'these indicators when they are based on '
                                                  'meaningful, verified data.'}]},
                'learner': {'title': 'My Learning Journey',
                            'welcome': 'Hello, [First Name].',
                            'intro': 'Ready to discover something new today? Your lessons, '
                                     'activities and learning resources are waiting for you.',
                            'subIntro': 'You do not have to understand everything at once. Keep '
                                        'asking, practising and moving forward.',
                            'cards': ['My Learning Areas',
                                      'Lessons to Explore',
                                      'Assignments to Complete',
                                      'Upcoming Assessments',
                                      'Recently Viewed Books',
                                      'Learning Progress'],
                            'sections': [{'title': 'Continue Learning',
                                          'copy': 'Pick up where you left off. Return to a lesson '
                                                  'or resource you recently visited.'},
                                         {'title': 'My Next Activities',
                                          'copy': 'Here are the activities your teachers have '
                                                  'assigned. Check the instructions and remember '
                                                  'to submit your work before the due date.'},
                                         {'title': 'A Little Progress Goes a Long Way',
                                          'copy': 'Your learning progress reflects the activities '
                                                  'and lessons recorded on the platform. Keep '
                                                  'building on what you have already learned.'}],
                            'actions': ['Continue Learning']},
                'parent': {'title': "Your Family's Learning Space",
                           'welcome': 'Welcome, [Parent Name].',
                           'intro': "Stay connected to your child's learning. Here you can follow "
                                    'school updates, review progress and keep up with the '
                                    'activities that matter.',
                           'subIntro': 'A little interest, a timely conversation and encouragement '
                                       'at home can make a difference.',
                           'cards': ['Linked Children',
                                     'Recent Attendance',
                                     'Upcoming Activities',
                                     'Recent Assessment Updates',
                                     'Unread School Notices'],
                           'sections': [{'title': 'Your Children',
                                         'copy': 'Select a learner to view their school '
                                                 'information, attendance and available progress '
                                                 'reports.'},
                                        {'title': 'Recent School Updates',
                                         'copy': 'Keep up with announcements and messages shared '
                                                 "by your child's school."},
                                        {'title': 'Learning at a Glance',
                                         'copy': 'Review recent learning activity and feedback '
                                                 'recorded by teachers.'}]}},
 'admin': {'schools': {'title': 'School Directory',
                       'intro': 'Every school on KLB Elimu has its own learning environment. This '
                                'is where you manage registrations, verification, school '
                                'information and platform access.',
                       'registrationHelp': "Provide the school's official information as it "
                                           'appears in its institutional records. The details will '
                                           'be used for verification and account management.',
                       'actions': ['Register School',
                                   'Import Schools',
                                   'Export School Records',
                                   'Review Pending Applications'],
                       'fields': ['Official school name',
                                  'School registration or identification number',
                                  'Education level',
                                  'School category',
                                  'Ownership type',
                                  'County',
                                  'Sub-county',
                                  'Physical address',
                                  'Official email',
                                  'Contact phone',
                                  'Headteacher or principal',
                                  "School administrator's email",
                                  "School administrator's phone",
                                  'Preferred account username'],
                       'statuses': [{'label': 'Pending Review',
                                     'copy': 'The application has been received and is awaiting '
                                             'verification.'},
                                    {'label': 'Active',
                                     'copy': 'The school has been approved and can access its '
                                             'allocated services.'},
                                    {'label': 'Information Required',
                                     'copy': 'Additional details are needed before the application '
                                             'can be approved.'},
                                    {'label': 'Suspended',
                                     'copy': 'Access to the school environment has temporarily '
                                             'been restricted.'},
                                    {'label': 'Rejected',
                                     'copy': 'The application was not approved. The decision and '
                                             'reason should be recorded and communicated.'},
                                    {'label': 'Archived',
                                     'copy': "The school's platform record has been retained but "
                                             'is no longer active.'}],
                       'profileTitle': 'School Profile',
                       'profileIntro': "View and manage the institution's official details, "
                                       'account status and learning environment configuration.',
                       'profileSections': ['General Information',
                                           'Location and Contacts',
                                           'Institutional Details',
                                           'School Administrator',
                                           'Education Levels',
                                           'Subscription Details',
                                           'Account Status',
                                           'Activity History'],
                       'approvedMessage': 'The school has been approved and its account is now '
                                          'active. The designated administrator can proceed with '
                                          "setting up the school's learning environment.",
                       'informationRequestedMessage': 'The school application needs a little more '
                                                      'information before it can proceed. Review '
                                                      'the requested changes and update the '
                                                      'application accordingly.'},
           'users': {'title': 'Platform Users',
                     'intro': 'Manage the people who make KLB Elimu work. Review accounts, assign '
                              'appropriate roles and make sure users have access to the areas '
                              'relevant to their responsibilities.',
                     'roleHelp': "Choose the role that reflects the user's responsibilities. "
                                 'Access should be limited to the information and functions the '
                                 'person needs to carry out their work.',
                     'categories': ['KLB administrators',
                                    'School administrators',
                                    'Teachers',
                                    'Learners',
                                    'Parents',
                                    'Support personnel'],
                     'actions': ['Create User',
                                 'Invite User',
                                 'Edit Profile',
                                 'Assign Role',
                                 'Reset Password',
                                 'Suspend Account',
                                 'Reactivate Account',
                                 'View Activity'],
                     'statuses': ['Invitation Sent',
                                  'Activation Required',
                                  'Active',
                                  'Locked',
                                  'Suspended',
                                  'Archived']},
           'curriculum': {'title': 'Curriculum and Learning Structure',
                          'intro': 'A learning platform should reflect how education is organised, '
                                   'not force schools into an unsuitable structure. Use this area '
                                   'to manage the approved education levels, grades, learning '
                                   'areas, subjects and curriculum structures supported by KLB '
                                   'Elimu.',
                          'help': 'Curriculum structures should be based on verified and approved '
                                  'source material. Changes should be version-controlled so that '
                                  'previously completed lessons and learner records remain '
                                  'associated with the correct curriculum version.',
                          'sections': ['Curriculum Frameworks',
                                       'Education Levels',
                                       'Grades and Classes',
                                       'Learning Areas',
                                       'Subjects',
                                       'Strands',
                                       'Sub-strands',
                                       'Learning Outcomes',
                                       'Assessment Approaches',
                                       'Curriculum Versions'],
                          'statuses': ['Draft',
                                       'Under Review',
                                       'Approved for Use',
                                       'Published',
                                       'Retired'],
                          'important': 'Do not automatically create or publish official curriculum '
                                       'content based on assumptions. Only authorised curriculum '
                                       'administrators should approve official structures.'},
           'content': {'title': 'Content Management',
                       'intro': 'This is where educational knowledge is prepared, organised and '
                                'made available across the platform. Manage the digital books, '
                                'teaching materials, assessments, audio, videos and other approved '
                                'resources that support learning.',
                       'sections': [{'title': 'Resource Catalogue',
                                     'copy': 'View all educational materials registered on the '
                                             'platform.'},
                                    {'title': 'Upload New Resource',
                                     'copy': 'Add a book, document, audio recording, video or '
                                             'other supported learning material.'},
                                    {'title': 'Categories and Subjects',
                                     'copy': 'Organise resources according to education level, '
                                             'grade, subject, topic and content type.'},
                                    {'title': 'Publishing Queue',
                                     'copy': 'Review materials awaiting approval or publication.'},
                                    {'title': 'Access Management',
                                     'copy': 'Determine which users, schools or subscription '
                                             'packages can access each resource.'},
                                    {'title': 'Content Performance',
                                     'copy': 'View access activity, downloads and usage trends '
                                             'where the applicable licensing permits.'}],
                       'fields': ['Resource title',
                                  'Short description',
                                  'Full description',
                                  'Resource category',
                                  'Education level',
                                  'Grade',
                                  'Learning area or subject',
                                  'Topic',
                                  'Strand or sub-strand, where applicable',
                                  'Resource type',
                                  'Language',
                                  'Author or content creator',
                                  'Publisher',
                                  'Publication date',
                                  'ISBN, where applicable',
                                  'File upload',
                                  'Thumbnail or cover image',
                                  'Access conditions',
                                  'Licence information',
                                  'Keywords',
                                  'Publishing status'],
                       'statuses': [{'label': 'Draft content',
                                     'copy': 'This resource is being prepared. It is not yet '
                                             'available to schools or learners.'},
                                    {'label': 'Under Review',
                                     'copy': 'The resource has been submitted for review and '
                                             'publication approval.'},
                                    {'label': 'Published',
                                     'copy': 'The resource is available to the users permitted by '
                                             'its access conditions.'},
                                    {'label': 'Archived',
                                     'copy': 'This resource is no longer being offered for new '
                                             'access, but historical records have been retained.'}],
                       'published': 'The resource has been published successfully and is now '
                                    'available to the users included in its access settings.'},
           'subscriptions': {'title': 'School Subscriptions',
                             'intro': 'Manage the subscription arrangements that give schools '
                                      'access to KLB Elimu. Review active packages, renewals, '
                                      'payment records and services assigned to each institution.',
                             'sections': ['Available Packages',
                                          'Active Subscriptions',
                                          'Pending Subscriptions',
                                          'Expiring Subscriptions',
                                          'Expired Subscriptions',
                                          'Payment Records',
                                          'Renewal History',
                                          'Custom Institutional Agreements'],
                             'statuses': ['Pending Payment',
                                          'Pending Activation',
                                          'Active',
                                          'Renewal Due',
                                          'Expired',
                                          'Suspended',
                                          'Cancelled'],
                             'expiryReminder': "Your school's KLB Elimu subscription is "
                                               'approaching its renewal date. Review your current '
                                               'package and complete the renewal process to '
                                               'maintain access to the subscribed services.',
                             'expiredMessage': 'This subscription has expired. The school can '
                                               'review its subscription options or contact KLB for '
                                               'renewal assistance.',
                             'important': 'Do not automatically delete learner records, school '
                                          'information or previously recorded academic results '
                                          'because a subscription expires.'},
           'payments': {'title': 'Financial Records',
                        'intro': 'Keep a clear record of subscription payments, digital resource '
                                 'purchases, refunds and other approved platform transactions.',
                        'sections': ['Transaction History',
                                     'Successful Payments',
                                     'Pending Payments',
                                     'Failed Transactions',
                                     'Refunds',
                                     'Receipts',
                                     'Payment Reconciliation'],
                        'statuses': ['Initiated',
                                     'Awaiting Confirmation',
                                     'Successful',
                                     'Failed',
                                     'Reversed',
                                     'Refunded'],
                        'confirmation': 'The payment has been confirmed and the associated '
                                        'transaction record has been updated.',
                        'important': 'Do not activate a paid entitlement merely because a user has '
                                     'uploaded a payment screenshot. Activation should follow '
                                     'verified transaction confirmation.'},
           'reports': {'title': 'Platform Insights',
                       'intro': 'Numbers are useful when they help explain what is happening. Use '
                                'these reports to understand platform adoption, learning resource '
                                'usage, school activity and operational performance.',
                       'reports': [{'title': 'School Adoption Report',
                                    'copy': 'View school registrations, approvals, active '
                                            'institutions and subscriptions.'},
                                   {'title': 'User Activity Report',
                                    'copy': 'Understand how different user groups access and use '
                                            'the platform.'},
                                   {'title': 'Learning Resource Report',
                                    'copy': 'See which books and educational resources are being '
                                            'accessed.'},
                                   {'title': 'Assessment Report',
                                    'copy': 'Review available assessment activity and aggregated '
                                            'learner performance.'},
                                   {'title': 'Subscription Report',
                                    'copy': 'Monitor renewals, subscription revenue and '
                                            'outstanding payments.'},
                                   {'title': 'Support Report',
                                    'copy': 'Track reported issues, response activity and '
                                            'resolution patterns.'}],
                       'filters': ['Date range',
                                   'County',
                                   'School',
                                   'Education level',
                                   'Grade',
                                   'Subject',
                                   'User category',
                                   'Subscription status',
                                   'Content category'],
                       'important': 'Important: Individual learner information must only be '
                                    'displayed to authorised users. Aggregate platform reports '
                                    "should not expose children's identities unnecessarily."},
           'support': {'title': 'KLB Support Centre',
                       'intro': 'A learning platform is only useful when people can get help using '
                                'it. Manage school enquiries, account issues, technical problems '
                                'and requests for assistance here.',
                       'categories': ['Account and Login Problems',
                                      'School Registration',
                                      'Teacher and Learner Accounts',
                                      'Learning Materials',
                                      'Assignments and Assessments',
                                      'Payments and Subscriptions',
                                      'Technical Problems',
                                      'General Enquiries'],
                       'priorities': ['Low', 'Normal', 'High', 'Critical'],
                       'statuses': ['New',
                                    'Assigned',
                                    'In Progress',
                                    'Awaiting School Response',
                                    'Escalated',
                                    'Resolved',
                                    'Closed'],
                       'confirmation': 'Your support request has been received. Keep the ticket '
                                       'reference for future follow-up. You can return to the '
                                       'Support Centre to view its progress.'},
           'communications': {'title': 'Platform Communications',
                              'intro': 'Share useful information with the right people at the '
                                       'right time. Create announcements for all users, selected '
                                       'schools or particular user groups.',
                              'categories': ['Platform Updates',
                                             'School Notices',
                                             'Learning Announcements',
                                             'Assessment Reminders',
                                             'Subscription Notices',
                                             'Maintenance Updates',
                                             'Important Alerts'],
                              'fields': ['Announcement title',
                                         'Message',
                                         'Target audience',
                                         'Selected schools, where applicable',
                                         'Publication date',
                                         'Expiry date',
                                         'Delivery channels',
                                         'Priority',
                                         'Publication status'],
                              'exampleTitle': 'Introducing the KLB Digital Library',
                              'exampleMessage': 'The KLB Digital Library brings selected '
                                                'educational publications and supplementary '
                                                'resources into your learning environment. Visit '
                                                'the library, explore available titles and check '
                                                'the access information for each resource.',
                              'exampleAction': 'Explore the Library'},
           'audit': {'title': 'Activity and Security Records',
                     'intro': 'Important changes should never happen without a record. This area '
                              'provides an auditable history of important activities across the '
                              'platform.',
                     'records': ['User logins and failed login attempts.',
                                 'Account creation and suspension.',
                                 'Role and permission changes.',
                                 'School approvals.',
                                 'Content uploads and publication.',
                                 'Subscription changes.',
                                 'Payment status changes.',
                                 'Important learner record changes.',
                                 'Administrative configuration changes.'],
                     'columns': ['Date and time',
                                 'User',
                                 'Action',
                                 'Affected record',
                                 'Previous value, where appropriate',
                                 'New value, where appropriate',
                                 'Source or device information, where appropriate'],
                     'important': 'Sensitive information, passwords and authentication secrets '
                                  'must never appear in audit logs.'},
           'settings': {'title': 'Platform Settings',
                        'intro': 'Configure the operational settings that keep KLB Elimu '
                                 'consistent, secure and dependable.',
                        'sections': ['Platform Identity',
                                     'Branding',
                                     'Email Configuration',
                                     'SMS Configuration',
                                     'Authentication',
                                     'Password Policies',
                                     'Role Permissions',
                                     'File Upload Limits',
                                     'Storage',
                                     'Notification Preferences',
                                     'Session Management',
                                     'Maintenance Settings',
                                     'Backup and Recovery',
                                     'Integration Configuration'],
                        'backupTitle': 'Protect what the platform has built.',
                        'backupContent': 'Schools build valuable records over time. Digital '
                                         'learning materials, assessment histories and '
                                         'administrative information must be protected against '
                                         'accidental loss and technical failure. Manage the '
                                         "platform's backup history and recovery procedures from "
                                         'this area.',
                        'backupActions': ['Create Backup',
                                          'Download Backup',
                                          'View Backup History',
                                          'Restore Backup',
                                          'Configure Backup Schedule'],
                        'backupNote': 'Every backup record should show its creation date, scope, '
                                      'size, status and initiating administrator. Restoration '
                                      'should require appropriate elevated permissions and a '
                                      'confirmation process.'}},
 'school': {'profile': {'title': 'Your School Information',
                        'intro': "This is your school's official profile on KLB Elimu. Keep the "
                                 'information accurate so that communication, reporting and '
                                 'account management remain reliable.',
                        'sections': ['General Information',
                                     'School Contacts',
                                     'Physical Location',
                                     'Education Levels Offered',
                                     'School Leadership',
                                     'School Administrator',
                                     'Registration Information',
                                     'Subscription Details'],
                        'action': 'Update School Information',
                        'confirmed': 'Your school information has been updated successfully.'},
            'academicSetup': {'title': 'Prepare Your Academic Year',
                              'intro': 'Every school year brings a fresh set of classes, learning '
                                       'activities and responsibilities. Set up the academic '
                                       'structure before teachers and learners begin their work.',
                              'sections': [{'title': 'Academic Years',
                                            'copy': 'Create and manage the years in which your '
                                                    'school operates.'},
                                           {'title': 'Terms and Learning Periods',
                                            'copy': "Configure the school's academic calendar and "
                                                    'relevant learning periods.'},
                                           {'title': 'Classes and Streams',
                                            'copy': 'Organise learners according to the classes '
                                                    'and streams used by your institution.'},
                                           {'title': 'Learning Areas and Subjects',
                                            'copy': 'Set up the subjects or learning areas taught '
                                                    'at each education level.'},
                                           {'title': 'Academic Calendar',
                                            'copy': 'Record important dates, school opening '
                                                    'periods, examination periods and other '
                                                    'academic events.'}],
                              'sampleEvents': ['School Opening Day',
                                               'Mid-Term Learning Review',
                                               'Assessment Period',
                                               'Parent Engagement Day',
                                               'End-of-Term Activities'],
                              'sampleNote': 'These are demonstration entries, not an official '
                                            'national school calendar:',
                              'important': 'Important: Only authorised users should publish '
                                           'official school calendar dates.'},
            'learners': {'title': 'Our Learners',
                         'intro': 'Every learner has a record worth getting right. Manage '
                                  'admissions, class placement, contact information and academic '
                                  'history from one organised workspace.',
                         'actions': ['Register Learner',
                                     'Import Learners',
                                     'View Learner Records',
                                     'Update Class Placement',
                                     'Transfer Learner',
                                     'View Academic History',
                                     'Export Learner Register'],
                         'fields': ['First name',
                                    'Middle name',
                                    'Last name',
                                    'Date of birth',
                                    'Gender, where required for legitimate school administration',
                                    'Admission number',
                                    'Education level',
                                    'Grade or class',
                                    'Stream',
                                    'Admission date',
                                    'Previous school, where applicable',
                                    'Parent or guardian details',
                                    'Parent or guardian contact',
                                    'Emergency contact, where required',
                                    'Profile photograph, optional',
                                    'Additional support or accessibility information, where '
                                    'appropriate and lawfully collected'],
                         'registrationHelp': "Enter the learner's details carefully. The "
                                             "information will form part of the learner's school "
                                             'record and will be used by authorised teachers and '
                                             'administrators.',
                         'admissionHelp': 'Generate the admission number automatically using the '
                                          "school's approved numbering pattern. Example "
                                          'demonstration format: ADM-KLB-0003-2026. The actual '
                                          'format should be configurable by each school. The '
                                          'system must check for duplicates before saving.',
                         'profileTitle': 'Learner Profile',
                         'profileSections': ['Personal Information',
                                             'Admission Details',
                                             'Current Class',
                                             'Parent or Guardian',
                                             'Attendance History',
                                             'Learning Activities',
                                             'Assessment Records',
                                             'Academic Progress',
                                             'Documents, where permitted',
                                             'Account Access'],
                         'profileCopy': "A learner's record should tell a clear story of their "
                                        'time at school. Keep important information accurate and '
                                        'ensure it is only available to authorised users.'},
            'teachers': {'title': 'Our Teaching Team',
                         'intro': 'Behind every learning experience is a teacher preparing, '
                                  'explaining, guiding and encouraging. Manage your teaching team '
                                  'and make sure everyone has the right classes, subjects and '
                                  'responsibilities.',
                         'actions': ['Register Teacher',
                                     'Invite Teacher',
                                     'Assign Classes',
                                     'Assign Subjects',
                                     'Update Teacher Details',
                                     'Review Teaching Assignments',
                                     'Manage Account Access'],
                         'fields': ['Full name',
                                    'Staff number',
                                    'Email address',
                                    'Phone number',
                                    'Designation',
                                    'Education or professional details, where required',
                                    'Assigned education level',
                                    'Assigned classes',
                                    'Assigned subjects or learning areas',
                                    'Account status'],
                         'welcome': 'Welcome to [School Name], [Teacher Name].',
                         'welcomeCopy': 'Your teaching workspace is ready to help you organise '
                                        'your classes, prepare lessons and follow the progress of '
                                        'your learners.'},
            'classes': {'title': 'Classes and Learning Areas',
                        'intro': 'Bring learners, teachers and learning activities together in a '
                                 'clear academic structure.',
                        'fields': ['Class name',
                                   'Education level',
                                   'Grade',
                                   'Stream',
                                   'Academic year',
                                   'Class teacher',
                                   'Number of learners',
                                   'Assigned learning areas',
                                   'Class status'],
                        'profileIntro': 'This is the learning space for [Academic Year]. View the '
                                        'learners, teachers, learning areas and activities '
                                        'associated with this class.',
                        'profileSections': ['Class Overview',
                                            'Learner Register',
                                            'Assigned Teachers',
                                            'Learning Areas',
                                            'Attendance',
                                            'Assessments',
                                            'Academic Reports']},
            'guardians': {'title': 'Parent Connections',
                          'intro': "A learner's education involves more than the classroom. Keep "
                                   'parents and guardians appropriately connected to school '
                                   "communication and their children's progress.",
                          'features': ['Register Parent or Guardian',
                                       'Link Parent to Learner',
                                       'Manage Multiple Children',
                                       'Verify Contact Information',
                                       'Activate Parent Account',
                                       'Update Communication Preferences'],
                          'linking': 'Link this parent or guardian to the relevant learner record. '
                                     'Only verified and authorised relationships should provide '
                                     "access to a child's educational information."},
            'attendance': {'title': 'School Attendance',
                           'intro': 'Attendance is one of the simplest ways to understand a '
                                    "learner's participation in school. Record it consistently and "
                                    'use the information to identify patterns that may need '
                                    'attention.',
                           'options': ['Present', 'Absent', 'Late', 'Excused'],
                           'dashboard': ["Today's Attendance",
                                         'Absent Learners',
                                         'Late Arrivals',
                                         'Attendance by Class',
                                         'Weekly Attendance Summary',
                                         'Monthly Attendance Report'],
                           'teacherHelp': 'Select the relevant class and record attendance for the '
                                          'current learning session. Review your entries before '
                                          'submitting the register.',
                           'parentMessage': '[ Learner Name ] has been marked absent on [Date] at '
                                            '[School Name]. Please contact the school through the '
                                            'approved communication channel if you need '
                                            'clarification.',
                           'privacyNote': 'Use notification delivery preferences and '
                                          "school-approved procedures. Avoid revealing one child's "
                                          'information to another parent.'},
            'assessments': {'title': 'Assessment Overview',
                            'intro': 'Follow assessment activities across your school and '
                                     'understand which classes have completed their scheduled '
                                     'assessments and which records still need attention.',
                            'sections': ['Scheduled Assessments',
                                         'Completed Assessments',
                                         'Pending Marking',
                                         'Assessment Records',
                                         'Class Performance',
                                         'Assessment Reports']},
            'reports': {'title': 'Academic and School Reports',
                        'intro': 'Good reporting helps a school see beyond individual marks. '
                                 'Review learner participation, attendance, assessment progress '
                                 'and class-level trends.',
                        'reports': ['Learner Register',
                                    'Class Register',
                                    'Teacher Allocation',
                                    'Attendance Summary',
                                    'Assessment Summary',
                                    'Individual Learner Progress',
                                    'Class Performance',
                                    'Academic Period Report']},
            'announcements': {'title': 'Keep Your School Informed',
                              'intro': 'Share information that matters with the people who need '
                                       'it. Publish school notices and make important updates '
                                       'available to the relevant teachers, learners and parents.',
                              'categories': ['Academic Updates',
                                             'School Activities',
                                             'Assessment Notices',
                                             'Parent Notices',
                                             'General Announcements',
                                             'Important Reminders'],
                              'exampleTitle': 'Preparing for the New Learning Term',
                              'exampleMessage': 'As we prepare for the new learning period, '
                                                'teachers are encouraged to review their class '
                                                'assignments and ensure that available learning '
                                                'resources are in place. Learners and parents '
                                                'should check the platform regularly for relevant '
                                                'school updates.'},
            'subscription': {'title': 'Your KLB Elimu Plan',
                             'intro': "Review your school's current subscription, available "
                                      'services, renewal information and any account-related '
                                      'notices.',
                             'display': ['Current Package',
                                         'Subscription Status',
                                         'Start Date',
                                         'Expiry or Renewal Date',
                                         'Included Services',
                                         'Available Upgrades',
                                         'Payment History']},
            'support': {'title': 'How can we help your school?',
                        'intro': 'Whether you need help with learner registration, teacher access, '
                                 'learning resources or a technical issue, send your request to '
                                 'the KLB support team.',
                        'action': 'Submit Support Request'}},
 'teacher': {'classes': {'title': 'The Classes I Teach',
                         'intro': 'All your assigned classes, brought together in one place. '
                                  'Select a class to view its learners, learning areas, attendance '
                                  'and activities.',
                         'cardFields': ['Class name',
                                        'Number of learners',
                                        'Assigned learning areas',
                                        'Next scheduled lesson',
                                        'Outstanding assessments'],
                         'action': 'Open Class'},
             'lessonPlanner': {'title': 'Plan Your Next Lesson',
                               'intro': 'A good lesson starts before the classroom session. '
                                        'Organise your topic, identify the learning outcomes and '
                                        'bring together the materials your learners will need.',
                               'fields': ['Lesson title',
                                          'Education level',
                                          'Grade or class',
                                          'Learning area or subject',
                                          'Curriculum version',
                                          'Strand',
                                          'Sub-strand',
                                          'Learning outcomes',
                                          'Lesson objectives',
                                          'Lesson introduction',
                                          'Teaching activities',
                                          'Learning resources',
                                          'Assessment activity',
                                          'Expected duration',
                                          'Lesson date',
                                          'Publication status'],
                               'structure': [{'title': 'Before the lesson',
                                              'copy': 'What should learners already know? Which '
                                                      'materials should be ready?'},
                                             {'title': 'Introduce the topic',
                                              'copy': 'Start with a question, familiar example or '
                                                      'short activity that connects the lesson to '
                                                      'what learners already understand.'},
                                             {'title': 'Explore the concept',
                                              'copy': 'Explain the new idea using appropriate '
                                                      'examples and learning resources.'},
                                             {'title': 'Practise together',
                                              'copy': 'Give learners an opportunity to apply the '
                                                      'idea with teacher guidance.'},
                                             {'title': 'Independent activity',
                                              'copy': 'Allow learners to demonstrate their '
                                                      'understanding.'},
                                             {'title': 'Check for understanding',
                                              'copy': 'Review responses, ask questions and '
                                                      'identify concepts that may need further '
                                                      'explanation.'},
                                             {'title': 'After the lesson',
                                              'copy': 'Record observations, provide feedback and '
                                                      'decide whether learners need additional '
                                                      'practice.'}]},
             'materials': {'title': 'Resources for My Lessons',
                           'intro': 'The right resource can make a difficult idea easier to '
                                    "understand. Find approved KLB publications, your school's "
                                    'teaching materials and other resources available to your '
                                    'account.',
                           'filters': ['Grade',
                                       'Subject',
                                       'Topic',
                                       'Resource type',
                                       'Language',
                                       'Access availability'],
                           'actions': ['Preview',
                                       'Add to Lesson',
                                       'Save to My Resources',
                                       'Download, where permitted']},
             'assignments': {'title': 'Assignments and Practice',
                             'intro': 'Give learners an opportunity to apply what they have '
                                      'learned. Create activities, set submission instructions and '
                                      'review their work.',
                             'fields': ['Assignment title',
                                        'Instructions',
                                        'Class',
                                        'Subject',
                                        'Related lesson',
                                        'Supporting resources',
                                        'Submission type',
                                        'Attachment, where applicable',
                                        'Assigned date',
                                        'Due date',
                                        'Maximum marks, where appropriate',
                                        'Assessment rubric',
                                        'Submission permissions'],
                             'exampleTitle': 'Practice with Fractions',
                             'exampleInstructions': "Use the examples from today's lesson to "
                                                    'complete the questions provided. Show the '
                                                    'steps you used to arrive at each answer. Read '
                                                    'through your work before submitting it. Where '
                                                    'you are unsure, explain how you approached '
                                                    'the question.',
                             'exampleFormat': 'Submission format: Written responses or approved '
                                              'file upload.',
                             'action': 'Publish Assignment',
                             'statuses': ['Draft',
                                          'Scheduled',
                                          'Published',
                                          'Open for Submission',
                                          'Submission Closed',
                                          'Awaiting Marking',
                                          'Completed',
                                          'Archived']},
             'assessments': {'title': 'Build an Assessment',
                             'intro': 'Create meaningful activities that help you understand what '
                                      'learners know, what they can demonstrate and where further '
                                      'guidance may be useful.',
                             'questionTypes': ['Multiple Choice',
                                               'True or False',
                                               'Short Answer',
                                               'Essay',
                                               'Matching',
                                               'Fill in the Blank',
                                               'File or Portfolio Submission',
                                               'Teacher-Recorded Practical Assessment'],
                             'fields': ['Assessment title',
                                        'Subject',
                                        'Class',
                                        'Curriculum mapping',
                                        'Instructions',
                                        'Questions',
                                        'Marks or assessment criteria',
                                        'Time allowance, where applicable',
                                        'Start and end dates',
                                        'Feedback settings',
                                        'Availability'],
                             'bankIntro': 'Save questions for future use and organise them by '
                                          'subject, topic, grade, question type and learning '
                                          'outcome. Questions should be reusable only where the '
                                          'relevant content and assessment licences permit.'},
             'marking': {'title': 'Review Learner Work',
                         'intro': 'Every submitted assignment is an opportunity to guide '
                                  "improvement. Review the learner's work, provide meaningful "
                                  'feedback and record the assessment outcome.',
                         'display': ['Learner name',
                                     'Submission date',
                                     'Submitted response or file',
                                     'Assessment criteria',
                                     'Marks or outcome',
                                     'Teacher comments',
                                     'Marking status'],
                         'feedback': [{'label': 'Strong understanding',
                                       'copy': 'You have explained the concept clearly and shown '
                                               'how you arrived at your answer. Keep using this '
                                               'approach when tackling similar questions.'},
                                      {'label': 'Needs another attempt',
                                       'copy': 'You have made a good start. Review the example '
                                               'discussed in class and pay attention to the second '
                                               'step. Try the question again with that in mind.'},
                                      {'label': 'Incomplete response',
                                       'copy': 'There are parts of this activity that still need '
                                               'your attention. Review the instructions and '
                                               'complete the missing sections before '
                                               'resubmitting.'},
                                      {'label': 'Encouragement',
                                       'copy': 'Progress comes from practising, reviewing and '
                                               'trying again. Keep going.'}],
                         'statuses': ['Not Submitted',
                                      'Submitted',
                                      'Awaiting Review',
                                      'Marked',
                                      'Returned for Revision',
                                      'Finalised']},
             'attendance': {'title': 'Take Class Attendance',
                            'intro': "Record the learners present for today's session and keep the "
                                     'class register up to date.',
                            'instruction': 'Select the correct class, confirm the date and mark '
                                           "each learner's attendance before submitting the "
                                           'register.',
                            'action': 'Submit Attendance',
                            'confirmation': 'Attendance has been recorded successfully for [Class '
                                            'Name] on [Date].'},
             'progress': {'title': 'Understanding My Learners',
                          'intro': "Assessment results are one part of a learner's story. Review "
                                   'the available records to understand participation, progress '
                                   'and areas where additional guidance may help.',
                          'show': ['Assessment history',
                                   'Assignment completion',
                                   'Topic progress',
                                   'Feedback history',
                                   'Attendance summary',
                                   'Learning outcomes and recorded evidence, where applicable'],
                          'important': 'Use performance information as a guide for teaching '
                                       'support, not as a permanent label for a learner.'},
             'announcements': {'title': 'Class Communication',
                               'intro': 'Share relevant updates with your assigned classes. Keep '
                                        'learners informed about lessons, activities, assignment '
                                        'deadlines and other learning matters.',
                               'exampleTitle': 'Remember to Complete Your Reading',
                               'exampleMessage': 'Before our next lesson, revisit the reading '
                                                 'material shared in class. Pay attention to the '
                                                 'examples and bring any questions you would like '
                                                 'us to discuss together.'}},
 'learner': {'learningAreas': {'title': "What I'm Learning",
                               'intro': 'Explore the subjects and learning areas assigned to you. '
                                        'Select one to find lessons, resources, practice '
                                        'activities and assessments.',
                               'cardFields': ['Subject or learning area',
                                              'Teacher',
                                              'Current topic',
                                              'Available lessons',
                                              'Pending activities',
                                              'Completed activities']},
             'lesson': {'title': "Today's Lesson",
                        'sections': ['Lesson introduction',
                                     'What you will learn',
                                     'Learning outcomes',
                                     'Reading materials',
                                     'Audio or video resources',
                                     'Examples',
                                     'Activities',
                                     'Practice questions',
                                     'Additional reading',
                                     'Related assignments'],
                        'intro': 'Take your time with this lesson. Read the explanation, look at '
                                 'the examples and try the activities. Return to any section that '
                                 'needs another look.',
                        'completeLabel': 'Mark Lesson as Complete',
                        'completeMessage': 'Well done! You have completed this lesson. Keep the '
                                           'momentum going with the next activity.'},
             'assignments': {'title': 'Work to Complete',
                             'intro': 'Here are the assignments your teachers have given you. Read '
                                      'each instruction carefully, prepare your response and '
                                      'submit your work before the deadline.',
                             'statuses': ['Not Started',
                                          'In Progress',
                                          'Submitted',
                                          'Awaiting Feedback',
                                          'Revision Requested',
                                          'Completed',
                                          'Overdue'],
                             'detail': 'Read the instructions before you begin. Make sure your '
                                       'response is complete and that you have selected the '
                                       'correct file before submitting.',
                             'confirmation': 'Your work has been submitted successfully. You can '
                                             'return to this assignment to review the submission '
                                             'status and any feedback from your teacher.'},
             'assessments': {'title': 'Show What You Have Learned',
                             'intro': 'Assessments give you an opportunity to demonstrate your '
                                      'understanding. Read the instructions, check the time '
                                      'available and complete each section carefully.',
                             'before': 'Once you begin, the assessment may have a limited '
                                       'completion time. Make sure you are ready before selecting '
                                       'Start Assessment.',
                             'startLabel': 'Start Assessment',
                             'confirmation': 'Your responses have been submitted. Your teacher '
                                             'will review them where marking is required.',
                             'completed': 'Assessment completed. You can review the results and '
                                          'feedback when they become available.'},
             'results': {'title': 'My Learning Progress',
                         'intro': 'Look back at the work you have completed, the feedback you have '
                                  'received and the areas where you have made progress.',
                         'sections': ['Assessment History',
                                      'Assignment Feedback',
                                      'Completed Lessons',
                                      'Learning Activities',
                                      'Teacher Comments',
                                      'Learning Outcomes'],
                         'support': 'Results are useful because they show where to begin your next '
                                    'step. When something is difficult, use your feedback to '
                                    'decide what to practise.'},
             'library': {'title': 'Books and Resources Worth Exploring',
                         'intro': 'Discover books, reading materials and other educational '
                                  'resources available to your account.',
                         'categories': ['My Textbooks',
                                        'Supplementary Reading',
                                        'Revision Materials',
                                        'Audio Learning',
                                        'Video Resources',
                                        'Saved Resources'],
                         'actions': ['Read Now',
                                     'Preview',
                                     'Continue Reading',
                                     'Save for Later',
                                     'Download, where permitted']},
             'downloads': {'title': 'My Offline Learning',
                           'intro': 'Your learning should not depend on being online every minute. '
                                    'Find permitted resources you have downloaded and continue '
                                    'studying where offline access is supported.',
                           'statuses': ['Available Offline',
                                        'Waiting to Download',
                                        'Downloading',
                                        'Updated Version Available',
                                        'Waiting to Synchronise',
                                        'Sync Complete']},
             'notifications': {'title': 'My Updates',
                               'intro': 'Find messages from your teachers and school, including '
                                        'assignment reminders, new lessons and important learning '
                                        'updates.',
                               'example': 'A new lesson has been added to your Mathematics '
                                          'learning area. Open it when you are ready.'},
             'profile': {'title': 'About Me',
                         'intro': 'View the personal and school information associated with your '
                                  'learning account.',
                         'sections': ['Personal Information',
                                      'My School',
                                      'My Class',
                                      'My Teachers',
                                      'Linked Parent or Guardian',
                                      'Account Settings'],
                         'important': 'Learners should not be allowed to change protected '
                                      'admission or institutional information themselves.'}},
 'parent': {'children': {'title': 'Your Children',
                         'intro': 'Select a learner to view their school information, attendance '
                                  'and available progress reports.'},
            'childProfile': {'title': '[Learner Name]',
                             'intro': "A closer look at [Learner Name]'s school journey.",
                             'sections': ['School and Class',
                                          'Current Learning Areas',
                                          'Attendance',
                                          'Assessment Feedback',
                                          'Learning Progress',
                                          'Teacher Communication',
                                          'Available Reports']},
            'attendance': {'title': 'School Attendance',
                           'intro': 'Follow the attendance records shared by the school and see '
                                    'the days your child has been marked present, absent, late or '
                                    'excused.',
                           'explanations': ['Present: The learner was recorded as attending '
                                            'school.',
                                            'Absent: The learner was recorded as not attending.',
                                            "Late: The learner arrived after the school's expected "
                                            'reporting time.',
                                            'Excused: The absence or late arrival has been '
                                            'recorded with an approved explanation.']},
            'progress': {'title': 'Learning Progress',
                         'intro': 'Learning develops over time. Review available teacher feedback, '
                                  'assessment results and recorded learning activities to '
                                  'understand how your child is progressing.',
                         'categories': ['Completed Learning Activities',
                                        'Recent Assessments',
                                        'Teacher Feedback',
                                        'Areas for Further Practice',
                                        'Learning Milestones'],
                         'support': 'Assessment records are one part of the picture. Speak with '
                                    "your child's teacher where you need additional context about "
                                    'their learning.'},
            'reports': {'title': "Your Child's Reports",
                        'intro': "View available school reports and keep a record of your child's "
                                 'learning progress.',
                        'reports': ['Attendance Summary',
                                    'Assessment Reports',
                                    'Academic Progress Report',
                                    'Teacher Feedback Summary'],
                        'important': 'Only show reports that the school has approved for parent '
                                     'access.'},
            'communication': {'title': 'Messages from School',
                              'intro': "Keep up with important information from your child's "
                                       'school and, where enabled, communicate with authorised '
                                       'teachers or school administrators.',
                              'example': 'Dear Parent or Guardian,\n'
                                         'We encourage you to review the latest learning feedback '
                                         'shared for your child. A conversation at home about what '
                                         'they have learned can help reinforce the classroom '
                                         'experience.\n'
                                         'Thank you for being part of their learning journey.'},
            'account': {'title': 'My Account',
                        'intro': 'Your account provides access to the learner records you are '
                                 'authorised to view. Keep your contact information current and '
                                 'protect your sign-in details.',
                        'sections': ['Personal Information',
                                     'Linked Learners',
                                     'Contact Information',
                                     'Notification Preferences',
                                     'Password and Security',
                                     'Privacy Settings']}},
 'library': {'internal': {'title': 'The Digital Library',
                          'headline': 'There is always something more to discover.',
                          'intro': 'Explore educational books, supplementary reading materials and '
                                   'learning resources available through KLB Elimu. Whether you '
                                   'are looking for a textbook to support a lesson, a revision '
                                   'resource for independent study or additional reading to '
                                   'explore a subject further, the library makes it easier to find '
                                   'what you need.',
                          'recent': 'Explore new resources that have been approved and published '
                                    'to the library.',
                          'recommended': 'Find resources associated with your subjects, classes '
                                         'and learning activities.',
                          'popular': 'See which available materials are receiving the most '
                                     'attention across eligible users.',
                          'continue': 'Return to books and resources you have recently accessed.',
                          'subjects': 'Browse educational materials according to the relevant '
                                      'learning area or subject.'},
             'categories': [{'title': 'Textbooks',
                             'copy': 'Core educational publications supporting classroom '
                                     'learning.'},
                            {'title': 'Revision and Practice',
                             'copy': 'Resources for reviewing concepts and practising questions.'},
                            {'title': 'Supplementary Readers',
                             'copy': 'Additional reading materials that develop knowledge and '
                                     'literacy.'},
                            {'title': 'Teacher Resources',
                             'copy': 'Teaching notes, guides and supporting instructional '
                                     'resources.'},
                            {'title': 'Audio Learning',
                             'copy': 'Educational recordings, narrated books and listening '
                                     'activities.'},
                            {'title': 'Video Learning',
                             'copy': 'Approved educational videos and demonstrations.'},
                            {'title': 'Assessments',
                             'copy': 'Practice tests, question sets and other assessment '
                                     'resources.'},
                            {'title': 'Reference Materials',
                             'copy': 'Additional materials for deeper exploration of topics.'}],
             'resourceCard': {'title': 'Exploring Mathematics: Practice and Discovery',
                              'category': 'Mathematics Practice',
                              'level': 'Primary',
                              'grade': 'Grade 5',
                              'format': 'Digital resource',
                              'description': 'A practice resource designed to help learners '
                                             'revisit mathematical concepts, work through examples '
                                             'and build confidence through guided exercises.',
                              'insideTitle': 'What you will find inside:',
                              'inside': ['Worked examples.',
                                         'Practice questions.',
                                         'Topic summaries.',
                                         'Guided activities.'],
                              'accessLabel': 'Demonstration resource — not a published KLB title.',
                              'note': 'This example is for interface demonstration only. It must '
                                      'not be presented as an actual KLB publication or used to '
                                      'imply a real ISBN or publishing record.'},
             'details': {'title': 'Resource Details',
                         'about': 'About this resource',
                         'included': 'Included in subscription',
                         'includedMessage': "This resource is available through your school's "
                                            'current subscription.',
                         'purchase': 'Purchase required',
                         'purchaseMessage': 'This resource is available for purchase. Review the '
                                            'applicable price and licensing conditions before '
                                            'proceeding.',
                         'preview': 'Preview available',
                         'previewMessage': 'Take a look inside before deciding whether this '
                                           'resource is right for you.',
                         'restricted': 'Access restricted',
                         'restrictedMessage': 'Your current account does not have access to this '
                                              'resource. Contact your school administrator for '
                                              'assistance.',
                         'note': 'Use the publisher-approved description. Do not generate a book '
                                 'description from an invented title and attribute it to KLB.'},
             'reader': {'features': ['Page navigation.',
                                     'Search within the book, where technically supported.',
                                     'Table of contents.',
                                     'Bookmarks.',
                                     'Reading progress.',
                                     'Text size controls, where format permits.',
                                     'Accessibility options.',
                                     'Audio playback, where available.',
                                     'Download controls based on licence permissions.'],
                        'intro': 'Settle in and explore. Your reading progress will be saved where '
                                 'supported, so you can return to where you stopped.',
                        'bookmark': 'This page has been added to your bookmarks.',
                        'progress': 'You last visited this resource on [Date]. Continue from where '
                                    'you left off.',
                        'restriction': 'This resource is available for online reading only under '
                                       'its current access conditions.'},
             'search': {'title': 'Resources for your search',
                        'intro': 'Here are the materials that match your search. Refine the '
                                 'results by subject, grade or resource type to narrow things '
                                 'down.',
                        'noResults': "We couldn't find a matching resource this time. Try another "
                                     'title, subject or keyword.',
                        'noCategory': 'There are no published resources in this category yet. '
                                      'Check back as more materials are added.'}},
 'demo': {'intro': 'The platform needs actual examples when it is first demonstrated. The '
                   'following material is original demonstration content and should be treated as '
                   'sample content for testing the interface, not an official KLB publication or '
                   'approved curriculum resource. It should be editable by authorised content '
                   'administrators.',
          'unit': {'title': 'Mathematics Foundations — Working with Fractions',
                   'area': 'Mathematics',
                   'level': 'Primary',
                   'grade': 'Grade 5',
                   'intro': 'Fractions are part of everyday life. We use them when sharing food, '
                            'measuring ingredients, dividing objects and comparing quantities. In '
                            'this learning unit, you will explore what fractions mean, how they '
                            'are represented and how to work with simple examples.',
                   'objectivesIntro': 'By the end of this learning unit, learners should be able '
                                      'to:',
                   'objectives': ['Explain a fraction as part of a whole.',
                                  'Identify the numerator and denominator.',
                                  'Recognise common fractions.',
                                  'Represent simple fractions using objects or diagrams.',
                                  'Solve basic fraction problems.'],
                   'lessons': [{'title': 'What is a fraction?',
                                'intro': 'Imagine sharing a cake equally between four friends. '
                                         'Each friend receives one of four equal pieces. That '
                                         'piece represents one-quarter of the whole cake. This is '
                                         'the idea behind a fraction: showing how much of a whole '
                                         'we have.',
                                'partsHeading': 'Understanding the parts',
                                'parts': 'Consider the fraction 3/4. The numerator is 3. It tells '
                                         'us how many parts we are considering. The denominator is '
                                         '4. It tells us how many equal parts make up the whole.',
                                'exampleHeading': 'Worked example',
                                'example': 'A chocolate bar is divided into 8 equal pieces. A '
                                           'learner eats 3 pieces. The fraction eaten is 3/8. The '
                                           'fraction remaining is 5/8.',
                                'thinkHeading': 'Think about it:',
                                'think': 'Why must the pieces be equal when representing a '
                                         'fraction of a whole?',
                                'activityHeading': 'Class activity:',
                                'activity': 'Draw a rectangle and divide it into four equal parts. '
                                            'Shade one part. Write the fraction represented by the '
                                            'shaded section.',
                                'checkHeading': 'Knowledge check:',
                                'check': ['In the fraction 2/5, what is the numerator?',
                                          'What does the denominator tell us?',
                                          'A fruit is divided into six equal pieces and two are '
                                          'eaten. What fraction was eaten? What fraction remains?'],
                                'answersHeading': 'Suggested answers:',
                                'answers': ['2',
                                            'The total number of equal parts in the whole.',
                                            '2/6.',
                                            '4/6.'],
                                'conclusion': 'A fraction helps us describe a part of something. '
                                              'Remember to identify the whole, check that its '
                                              'parts are equal and then count the parts being '
                                              'considered.',
                                'next': 'Comparing Simple Fractions.',
                                'rememberHeading': '',
                                'remember': '',
                                'practiceHeading': '',
                                'examples': [],
                                'answer': '',
                                'reflection': ''},
                               {'title': 'Comparing Simple Fractions',
                                'intro': 'Which is greater: one-half or one-quarter? Imagine two '
                                         'identical cakes. Divide one into two equal pieces and '
                                         'the other into four equal pieces. One-half represents a '
                                         'larger piece than one-quarter because the original whole '
                                         'is the same size.',
                                'partsHeading': '',
                                'parts': '',
                                'exampleHeading': '',
                                'example': '',
                                'thinkHeading': '',
                                'think': '',
                                'activityHeading': 'Practice activity:',
                                'activity': 'Arrange these fractions from smallest to largest: '
                                            '1/4, 1/2, 1/3.',
                                'checkHeading': '',
                                'check': [],
                                'answersHeading': 'Suggested answer:',
                                'answers': ['1/4, 1/3, 1/2.'],
                                'conclusion': '',
                                'next': '',
                                'rememberHeading': 'Remember:',
                                'remember': 'When comparing fractions, pay attention to the size '
                                            'of the whole and how many equal parts it has been '
                                            'divided into.',
                                'practiceHeading': 'Reflection:',
                                'examples': [],
                                'answer': '',
                                'reflection': 'Explain why the size of a whole matters when '
                                              'comparing fractions.'},
                               {'title': 'Fractions in Everyday Life',
                                'intro': 'Fractions are not only found in Mathematics books. We '
                                         'use them when sharing, measuring, cooking, shopping and '
                                         'describing quantities.',
                                'partsHeading': '',
                                'parts': '',
                                'exampleHeading': '',
                                'example': '',
                                'thinkHeading': '',
                                'think': '',
                                'activityHeading': 'Activity:',
                                'activity': 'Find three examples of fractions you can observe at '
                                            'home or school. Write each example and explain what '
                                            'the fraction represents.',
                                'checkHeading': '',
                                'check': [],
                                'answersHeading': '',
                                'answers': [],
                                'conclusion': 'Mathematics becomes easier to understand when we '
                                              'connect ideas to the things we see and do every '
                                              'day.',
                                'next': '',
                                'rememberHeading': '',
                                'remember': '',
                                'practiceHeading': 'Examples:',
                                'examples': ['Half a litre of milk.',
                                             'A quarter of an hour.',
                                             'Three-quarters of a metre.',
                                             'Half of a classroom activity completed.'],
                                'answer': '',
                                'reflection': ''}]},
          'assignment': {'title': 'Fractions Around Us',
                         'instructions': 'Look around your home or school and identify three '
                                         'situations where fractions are used. For each example: '
                                         'describe the object or situation; write the fraction '
                                         'involved; explain what the numerator represents; explain '
                                         'what the denominator represents. Present your work in '
                                         'writing or using labelled drawings.',
                         'submissionType': 'Written response or image attachment.',
                         'criteria': [{'criterion': 'Identifies three relevant examples',
                                       'marks': 3},
                                      {'criterion': 'Correctly represents the fractions',
                                       'marks': 3},
                                      {'criterion': 'Explains numerator and denominator',
                                       'marks': 2},
                                      {'criterion': 'Clarity and completeness', 'marks': 2}],
                         'total': 10,
                         'note': 'This marking scheme is illustrative and should be editable by '
                                 'the teacher.'},
          'quiz': {'title': 'A Quick Check on Fractions',
                   'instructions': 'Answer each question carefully. Select the best answer or '
                                   'provide a short response where requested.',
                   'questions': [{'prompt': 'In the fraction 3/5, which number is the denominator?',
                                  'options': ['A. 3', 'B. 5', 'C. 8', 'D. 2'],
                                  'answer': 'B.'},
                                 {'prompt': 'A cake is divided into four equal pieces. One piece '
                                            'is eaten. What fraction remains?',
                                  'options': ['A. 1/4', 'B. 2/4', 'C. 3/4', 'D. 4/4'],
                                  'answer': 'C.'},
                                 {'prompt': 'What does the numerator tell us?',
                                  'options': ['A. The total number of equal parts.',
                                              'B. The number of parts being considered.',
                                              'C. The size of the whole.',
                                              'D. The number of learners in a class.'],
                                  'answer': 'B.'},
                                 {'prompt': 'Write a fraction to represent two shaded parts out of '
                                            'six equal parts.',
                                  'options': [],
                                  'answer': '2/6.'},
                                 {'prompt': 'Explain why the parts of a whole should be equal when '
                                            'representing a fraction.',
                                  'options': [],
                                  'answer': 'Equal parts ensure that each part represents the same '
                                            'amount of the whole.'}]},
          'otherCourses': [{'title': 'English Language — Reading for Understanding',
                            'intro': 'Explore short reading passages, identify key ideas, develop '
                                     'vocabulary and practise answering questions about what you '
                                     'have read.'},
                           {'title': 'Science — Discovering the World Around Us',
                            'intro': 'Explore familiar natural and physical phenomena through '
                                     'observation, questions and simple learning activities.'},
                           {'title': 'Social Studies — Understanding Our Communities',
                            'intro': 'Explore how people, places and communities connect, and '
                                     'learn how our surroundings influence everyday life.'},
                           {'title': 'English Language — Writing with Purpose',
                            'intro': 'Practise organising ideas, constructing clear sentences and '
                                     'communicating information through writing.'},
                           {'title': 'Digital Literacy — Using Technology Responsibly',
                            'intro': 'Explore basic digital skills, safe technology use and '
                                     'responsible participation in digital environments.'}],
          'otherCoursesNote': 'These are sample digital learning catalogue entries for interface '
                              'testing, not claims about official KLB titles or approved '
                              'curriculum resources. Each course should have its own approved '
                              'grade, curriculum mapping, learning objectives, activities and '
                              'assessment records before being published.',
          'teacherGuide': {'title': 'A Guide to Preparing a Meaningful Lesson',
                           'intro': 'A good lesson gives learners something to think about, '
                                    'something to practise and an opportunity to demonstrate what '
                                    'they have understood.',
                           'checklist': ['Confirm the learning objectives.',
                                         'Review the relevant curriculum material.',
                                         'Prepare the learning resources.',
                                         'Identify questions to introduce the topic.',
                                         'Plan an activity that involves learners.',
                                         'Prepare a way to check understanding.',
                                         'Consider learners who may need additional support.'],
                           'closing': 'The best lessons do more than cover a topic. They give '
                                      'learners a reason to engage with it.'}},
 'notifications': {'school': {'accountApproved': 'Your school registration has been approved. You '
                                                 'can now sign in and begin setting up your '
                                                 "school's learning environment.",
                              'teacherCreated': 'A new teacher account has been created for your '
                                                'school. The teacher can complete the account '
                                                'activation process using the invitation sent to '
                                                'their registered contact.',
                              'learnerRegistered': 'A new learner has been added to your school '
                                                   "records. Review the learner's profile to "
                                                   'confirm that the class placement and contact '
                                                   'details are correct.',
                              'incompleteSetup': "Your school's initial setup is not yet complete. "
                                                 'Review the outstanding items to prepare the '
                                                 'learning environment for teachers and learners.',
                              'subscriptionReminder': "Your school's subscription is approaching "
                                                      'its renewal date. Review your current '
                                                      'package and plan the next renewal.'},
                   'teacher': {'classAssigned': 'You have been assigned to [Class Name]. Open your '
                                                'class dashboard to review the learners and '
                                                'assigned learning areas.',
                               'learnerAdded': 'A new learner has joined [Class Name]. Review the '
                                               'updated class register.',
                               'submissionReceived': '[Learner Name] has submitted the assignment '
                                                     '"[Assignment Title]". It is now available '
                                                     'for review.',
                               'deadlineApproaching': 'The submission deadline for "[Assignment '
                                                      'Title]" is approaching. Review the '
                                                      'outstanding submissions from your class.',
                               'resourcePublished': 'A new learning resource relevant to your '
                                                    'teaching area is available in the digital '
                                                    'library.',
                               'markingReminder': 'There are submitted assessments awaiting your '
                                                  'review. Visit your assessment workspace to '
                                                  'continue marking.'},
                   'learner': {'lessonPublished': 'Your teacher has added a new lesson to '
                                                  '[Learning Area]. Open it and see what you will '
                                                  'explore next.',
                               'newAssignment': 'There is a new assignment waiting for you in '
                                                '[Subject]. Read the instructions and check the '
                                                'submission date.',
                               'assignmentReminder': 'Remember to complete "[Assignment Title]" '
                                                     'before its due date.',
                               'feedbackAvailable': 'Your teacher has reviewed your work. Open the '
                                                    'assignment to see the feedback and '
                                                    'suggestions.',
                               'newAssessment': 'A new assessment has been assigned to you. Read '
                                                'the instructions and check when it is available.',
                               'lessonCompleted': 'You have completed "[Lesson Title]". Take a '
                                                  'moment to review what you have learned before '
                                                  'moving on.',
                               'resourceOffline': 'Your selected learning resource is ready for '
                                                  'offline access.'},
                   'parent': {'announcement': "Your child's school has shared a new announcement. "
                                              'Sign in to read the details.',
                              'resultAvailable': 'A new assessment result for [Learner Name] is '
                                                 'available for your review.',
                              'attendanceUpdate': 'A new attendance record has been made available '
                                                  'by the school for [Learner Name].',
                              'feedbackAvailable': 'New teacher feedback has been shared for '
                                                   '[Learner Name]. Sign in to view the available '
                                                   'information.',
                              'reportAvailable': 'A new academic report for [Learner Name] is '
                                                 'available.'},
                   'platform': {'maintenance': 'KLB Elimu will undergo scheduled maintenance on '
                                               '[Date] between [Start Time] and [End Time]. Some '
                                               'services may be temporarily unavailable during '
                                               'this period.',
                                'feature': 'We have introduced an improvement to KLB Elimu. Visit '
                                           'the platform to explore the updated feature.',
                                'security': 'A security-related change has been made to your '
                                            'account. Review your account activity and contact '
                                            'support if you do not recognise the activity.'}},
 'shared': {'pageIntroductions': {'overview': 'Here is a summary of the activities and information '
                                              'available to your account.',
                                  'records': 'View, manage and update the information associated '
                                             'with this section.',
                                  'reports': 'Explore the available records and reports to '
                                             'understand activity and progress.',
                                  'settings': 'Manage the preferences and account details '
                                              'available to your role.',
                                  'notifications': 'Keep track of important updates and messages '
                                                   'relevant to your account.'},
            'searchPlaceholderNote': 'Use specific descriptions rather than simply writing '
                                     '"Search".',
            'globalActions': ['Add New',
                              'Create Record',
                              'Edit Details',
                              'View Details',
                              'Save Changes',
                              'Save as Draft',
                              'Publish',
                              'Submit',
                              'Approve',
                              'Reject',
                              'Download',
                              'Export',
                              'Print',
                              'Archive',
                              'Restore',
                              'Cancel',
                              'Close'],
            'destructiveNote': 'Destructive actions should always have a clear warning and '
                               'confirmation step.',
            'loading': ['Preparing your dashboard...',
                        'Retrieving school records...',
                        'Opening your learning resources...',
                        'Saving your changes...',
                        'Submitting your assignment...',
                        'Preparing your report...',
                        'Checking your account...',
                        'Synchronising your offline activity...'],
            'success': {'recordSaved': 'Your changes have been saved successfully.',
                        'schoolCreated': 'The school record has been created. You can now continue '
                                         'with the verification process.',
                        'learnerAdded': 'The learner has been added to the school register.',
                        'teacherInvited': 'The invitation has been sent successfully.',
                        'lessonPublished': 'Your lesson is now available to the selected class.',
                        'assignmentCreated': 'Your assignment has been created and is available '
                                             'according to its publication settings.',
                        'resourceUploaded': 'Your resource has been uploaded. It will remain in '
                                            'draft or review status until it is approved for '
                                            'publication.',
                        'reportGenerated': 'Your report is ready. You can now view or download '
                                           'it.'},
            'errors': {'invalidLogin': 'We could not verify those sign-in details. Check your '
                                       'username and password and try again.',
                       'accountLocked': 'Your account has been temporarily locked following '
                                        'repeated unsuccessful sign-in attempts. Follow the '
                                        'account recovery instructions or contact your '
                                        'administrator.',
                       'sessionExpired': 'Your session has ended. Sign in again to continue.',
                       'noPermission': 'Your account does not have permission to perform this '
                                       'action.',
                       'duplicateAdmission': 'This admission number is already assigned to another '
                                             'learner. Review the number before continuing.',
                       'requiredMissing': 'Some required fields have not been completed. Review '
                                          'the highlighted fields and try again.',
                       'fileTooLarge': 'This file exceeds the permitted upload size. Choose a '
                                       'smaller file or an approved alternative format.',
                       'unsupportedFile': 'This file type is not supported. Check the permitted '
                                          'formats and upload the resource again.',
                       'connectionInterrupted': 'We lost the connection while processing your '
                                                'request. Check your internet connection before '
                                                'trying again.',
                       'submissionFailed': 'Your submission could not be completed. Your work may '
                                           'still be saved locally if the activity supports '
                                           'offline saving. Check its status before submitting '
                                           'again.',
                       'somethingWrong': 'We could not complete that action. Try again, or contact '
                                         'support if the problem continues. Include the reference '
                                         'number shown on this page.'},
            'confirmations': {'deleteRecord': 'Are you sure you want to delete this record? This '
                                              'action may affect related information. Check the '
                                              'details before proceeding.',
                              'suspendSchool': 'Suspending this school will restrict access '
                                               "according to the platform's suspension policy. "
                                               'Existing academic records should remain protected.',
                              'publishContent': 'You are about to make this resource available to '
                                                'the selected audience. Confirm that its '
                                                'description, content and access rights have been '
                                                'reviewed.',
                              'restoreBackup': 'Restoring this backup may replace current platform '
                                               'information. Confirm the backup scope and follow '
                                               'the recovery procedure before proceeding.'},
            'emptyStates': {'schools': {'title': 'No schools registered yet',
                                        'message': 'Schools will appear here once their '
                                                   'registration details have been submitted.'},
                            'learners': {'title': 'Your learner register is empty',
                                         'message': 'Add your first learner or import an existing '
                                                    'register to get started.'},
                            'teachers': {'title': 'Your teaching team is waiting',
                                         'message': 'Invite teachers and assign them to their '
                                                    'relevant classes.'},
                            'classes': {'title': 'No classes have been created',
                                        'message': 'Set up your classes and streams to begin '
                                                   'organising learners.'},
                            'lessons': {'title': 'No lessons yet',
                                        'message': "Your teachers' published lessons will appear "
                                                   'here.'},
                            'assignments': {'title': 'Nothing to submit right now',
                                            'message': 'New assignments will appear here when your '
                                                       'teachers publish them.'},
                            'assessments': {'title': 'No assessments available',
                                            'message': 'Check again when your teacher assigns an '
                                                       'assessment.'},
                            'resources': {'title': 'No resources found',
                                          'message': 'Try changing your search or exploring '
                                                     'another category.'},
                            'reports': {'title': 'No reports available yet',
                                        'message': 'Reports will appear when sufficient records '
                                                   'have been created.'},
                            'messages': {'title': 'Your inbox is clear',
                                         'message': 'New school and learning messages will appear '
                                                    'here.'},
                            'downloads': {'title': 'Nothing saved for offline learning',
                                          'message': 'Download permitted resources to make them '
                                                     'available offline.'},
                            'notifications': {'title': "You're all caught up",
                                              'message': 'Important updates will appear here when '
                                                         'they arrive.'}},
            'firstTime': {'schoolRegistration': 'Your school is not just creating an account. It '
                                                'is preparing a learning environment. Begin by '
                                                'confirming the official school details.',
                          'learnerRegistration': 'Start building your learner register. You can '
                                                 'add learners individually or import multiple '
                                                 'records using the approved template.',
                          'teacherRegistration': 'Invite the teachers who will prepare lessons, '
                                                 'manage learning activities and guide your '
                                                 'learners.',
                          'digitalLibrary': 'Your library is ready to receive learning resources. '
                                            'Start by exploring the resources already available to '
                                            'your account.'}},
 'support': {'accessibility': {'title': 'Make Learning Work for You',
                               'intro': 'People learn and interact with digital content in '
                                        'different ways. KLB Elimu should provide practical '
                                        'accessibility options that help users navigate the '
                                        'platform comfortably.',
                               'settings': ['Text size',
                                            'High contrast',
                                            'Reduced motion',
                                            'Improved text spacing',
                                            'Keyboard navigation',
                                            'Screen-reader compatibility',
                                            'Captions, where available',
                                            'Audio learning, where available'],
                               'message': 'Choose the display settings that make the platform '
                                          'easier for you to use. Your preferences should be saved '
                                          'to your account where supported.',
                               'special': 'Where a learner requires additional support, schools '
                                          'should be able to make appropriate arrangements without '
                                          'unnecessarily exposing sensitive personal information.'},
             'privacy': {'title': 'Your information deserves care.',
                         'intro': 'KLB Elimu is intended to support learning while respecting the '
                                  'privacy and security of the people who use it. Information '
                                  'should only be collected for legitimate purposes, made '
                                  'available to authorised users and handled according to '
                                  'applicable data protection requirements. Parents, teachers, '
                                  'learners and school administrators should understand what '
                                  'information is collected and how it is used.',
                         'acceptableUse': ['Protect their account credentials.',
                                           'Respect other users.',
                                           'Use educational resources in accordance with their '
                                           'access rights.',
                                           'Avoid uploading inappropriate or unauthorised content.',
                                           'Report suspicious activity.',
                                           'Follow school and platform rules.'],
                         'principles': ['Collect only necessary information.',
                                        'Apply role-based access.',
                                        "Restrict access to children's records.",
                                        'Provide appropriate parent or guardian safeguards.',
                                        'Maintain audit records.',
                                        'Protect data during storage and transmission.',
                                        'Support appropriate retention and deletion processes.'],
                         'note': "The final Privacy Notice, Terms of Use, Children's Data Policy "
                                 "and other legal documents must be reviewed and approved by KLB's "
                                 'legal and data protection teams before publication.'}}}

PRICING_SNAPSHOT = {'pageTitle': 'Plans that fit your school.',
 'title': 'Plans that fit your school.',
 'introduction': ['Schools have different sizes, resources and learning needs. KLB Elimu should '
                  'provide clear subscription options that make it easier to choose an appropriate '
                  'level of access.'],
 'suggestedPackagesTitle': 'Suggested packages',
 'packages': [{'name': 'Starter',
               'description': 'For schools beginning their digital learning journey.',
               'accessTitle': 'Suggested access:',
               'access': ['Basic school registration.',
                          'Limited learner and teacher accounts.',
                          'Essential learning tools.',
                          'Access to available introductory resources.']},
              {'name': 'School',
               'description': 'For schools ready to bring everyday learning activities together.',
               'accessTitle': 'Suggested access:',
               'access': ['School and user management.',
                          'Teacher and learner portals.',
                          'Lessons and assignments.',
                          'Assessments and reports.',
                          'Access to eligible library resources.']},
              {'name': 'School Plus',
               'description': 'For schools looking for more extensive learning and content '
                              'capabilities.',
               'accessTitle': 'Suggested access:',
               'access': ['All School package features.',
                          'Expanded digital content access.',
                          'Advanced reporting.',
                          'Additional storage and usage allowances.',
                          'Priority support.']},
              {'name': 'Institutional',
               'description': 'For school networks and large education organisations requiring '
                              'tailored arrangements.',
               'accessTitle': 'Suggested access:',
               'access': ['Customised licensing.',
                          'Multi-school management.',
                          'Dedicated onboarding.',
                          'Agreed integration and support arrangements.']}],
 'importantPricingNote': 'Final prices, learner limits, content entitlements, storage allowances '
                         'and support terms must be confirmed by KLB before these packages are '
                         'published. Do not invent prices or silently assign paid features.'}

NEW_CONTENT = {
    "appPages": APP_PAGES_SNAPSHOT,
    "publicPages.pricing": PRICING_SNAPSHOT,
}

FOOTER_LINK_PATH = "footer.infoLinks"
PRICING_LINK = {"label": "Pricing and Subscriptions", "href": "/pricing"}

ABOUT_IDENTITY_SNAPSHOT = {
    "identityTitle": "Proposed brand identity",
    "identity": [
        {"title": "Main tagline", "copy": "Every lesson opens a door."},
        {
            "title": "Supporting statement",
            "copy": "A place where teaching, learning and knowledge come together.",
        },
        {
            "title": "Brand personality",
            "copy": "Thoughtful, knowledgeable, welcoming and dependable.",
        },
        {"title": "Primary audience", "copy": "Schools, teachers, learners and parents."},
        {"title": "Writing style", "copy": "Clear, warm, professional and encouraging."},
    ],
}
NEW_CONTENT["publicPages.about.identityTitle"] = ABOUT_IDENTITY_SNAPSHOT["identityTitle"]
NEW_CONTENT["publicPages.about.identity"] = ABOUT_IDENTITY_SNAPSHOT["identity"]

OLD_WORDING = {
    "publicPages.learners.features.2": (
        "Access permitted learning materials.",
        "Download permitted learning materials.",
    ),
    "publicPages.help.categories.3.items.3": (
        "How to access permitted resources.",
        "How to download permitted resources.",
    ),
}


def _child(current, part):
    if isinstance(current, dict):
        return current.get(part)
    if isinstance(current, list) and part.isdigit():
        index = int(part)
        return current[index] if 0 <= index < len(current) else None
    return None


def _get(content, path):
    current = content
    for part in path.split("."):
        current = _child(current, part)
        if current is None:
            return None
    return current


def _set(content, path, value):
    parts = path.split(".")
    current = content
    for index, part in enumerate(parts[:-1]):
        if isinstance(current, dict):
            container = [] if parts[index + 1].isdigit() else {}
            current = current.setdefault(part, container)
        else:
            current = _child(current, part)
        if current is None:
            return False
    key = parts[-1]
    if isinstance(current, dict):
        current[key] = deepcopy(value)
        return True
    if isinstance(current, list) and key.isdigit():
        index = int(key)
        if 0 <= index < len(current):
            current[index] = deepcopy(value)
            return True
    return False


def _delete(content, path):
    parts = path.split(".")
    current = content
    for part in parts[:-1]:
        current = _child(current, part)
        if current is None:
            return False
    key = parts[-1]
    if isinstance(current, dict) and key in current:
        del current[key]
        return True
    if isinstance(current, list) and key.isdigit():
        index = int(key)
        if 0 <= index < len(current):
            current.pop(index)
            return True
    return False


def apply_app_pages(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    for record in SiteContent.objects.filter(key="public"):
        original = deepcopy(record.content or {})
        SiteContent.objects.get_or_create(
            key=BACKUP_KEY, defaults={"content": original},
        )
        content = deepcopy(original)
        changed = False
        for path, (old, new) in OLD_WORDING.items():
            if _get(content, path) == old:
                changed = _set(content, path, new) or changed
        for path, value in NEW_CONTENT.items():
            if _get(content, path) is None:
                changed = _set(content, path, value) or changed
        links = _get(content, FOOTER_LINK_PATH)
        if isinstance(links, list) and not any(
            isinstance(link, dict) and link.get("href") == PRICING_LINK["href"]
            for link in links
        ):
            links.append(deepcopy(PRICING_LINK))
            changed = True
        if changed:
            record.content = content
            record.save(update_fields=["content", "updated_at"])


def revert_app_pages(apps, schema_editor):
    SiteContent = apps.get_model("theming", "SiteContent")
    backup = SiteContent.objects.filter(key=BACKUP_KEY).first()
    for record in SiteContent.objects.filter(key="public"):
        if backup is not None:
            record.content = deepcopy(backup.content or {})
        else:
            content = deepcopy(record.content or {})
            for path, (old, new) in OLD_WORDING.items():
                if _get(content, path) == new:
                    _set(content, path, old)
            for path, value in NEW_CONTENT.items():
                if _get(content, path) == value:
                    _delete(content, path)
            links = _get(content, FOOTER_LINK_PATH)
            if isinstance(links, list):
                for link in list(links):
                    if link == PRICING_LINK:
                        links.remove(link)
            record.content = content
        record.save(update_fields=["content", "updated_at"])
    if backup is not None:
        backup.delete()


class Migration(migrations.Migration):
    dependencies = [
        ("theming", "0009_apply_klb_elimu_content_pack"),
    ]

    operations = [
        migrations.RunPython(apply_app_pages, revert_app_pages),
    ]
