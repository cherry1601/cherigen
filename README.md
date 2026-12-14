# \# Cherigen

# 

# A Telegram job-search assistant that compares job descriptions with your resume, shows the skills you are missing and keeps a log of your applications.

# 

# \## Features

# \- Separate profiles, so one person's data never mixes with another's

# \- Resume upload (PDF or DOCX)

# \- Job matching from pasted text, PDF or DOCX, rated High, Mid or Low

# \- Application Log with weekly and total counts

# \- Skill gap radar across the jobs you have checked

# 

# \## Commands

# | Command | What it does |

# |---|---|

# | `/start` | Welcome message and menu |

# | `/addprofile <name>` | Create a profile |

# | `/switch <name>` | Change profile |

# | `/profiles` | List profiles |

# | `/removeprofile <name>` | Delete a profile |

# | `/myresume` | Show the saved resume text |

# | `/summary` | Application counts |

# | `/applied` | Jobs you applied to |

# | `/gaps` | Most common missing skills |

# 

# \## Tech stack

# Python, python-telegram-bot, Gemini API, SQLite, pdfplumber, python-docx

# 

# \## How matching works

# Gemini lists the skills in a job description and checks them against the resume. The score is calculated in code, with required skills counting double: 70% or more is High, 40-69% is Mid, below 40% is Low. It measures resume fit, not the chance of being hired.

# 

# \## Setup

# 1\. `pip install -r requirements.txt`

# 2\. Create a `.env` file with `TELEGRAM\_TOKEN` and `GEMINI\_API\_KEY`

# 3\. `python bot.py`

# 

# \## Privacy

# Data is stored locally. Emails, links and phone numbers are removed from resume text before it is sent to Gemini; other details, such as your name and education, are still sent.

# 

# \## Planned

# What-if score, follow-up reminders, scam warnings and resume tailoring.

