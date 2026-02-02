import os
import time
import psutil
import urllib2
import smtplib
import schedule
from sys import argv
from email import encoders
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart

# Check Internet Connectivity
def is_connected():
    try:
        urllib2.urlopen('http://216.58.192.142', timeout=1)
        return True
    except urllib2.URLError:
        return False

# Send Mail with Log File
def MailSender(filename, time):
    try:
        fromaddr = "tejaspandure02@gmail.com"
        toaddr = "tejaspandure10@gmail.com"

        msg = MIMEMultipart()
        msg['From'] = fromaddr
        msg['To'] = toaddr

        body = """
        Hello %s,

        Welcome to Tejas Pandure.
        Please find attached document which contains log of running processes.
        Log file is created at : %s

        This is auto generated mail.

        Thanks & Regards,
        Tejas Pandure
        """ % (toaddr, time)

        Subject = """
        Tejas Pandure Process log generated at : %s
        """ % (time)

        msg['Subject'] = Subject
        msg.attach(MIMEText(body, 'plain'))

        attachment = open(filename, "rb")
        p = MIMEBase('application', 'octet-stream')
        p.set_payload((attachment).read())
        encoders.encode_base64(p)
        p.add_header('Content-Disposition', "attachment; filename= %s" % filename)
        msg.attach(p)

        s = smtplib.SMTP('smtp.gmail.com', 587)
        s.starttls()
        s.login(fromaddr, "yourpassword")
        text = msg.as_string()
        s.sendmail(fromaddr, toaddr, text)
        s.quit()

        print("Log file successfully sent through Mail")

    except Exception as E:
        print("Unable to send mail.", E)

# Process Logger
def ProcessLog(log_dir="Marvellous"):
    listprocess = []

    if not os.path.exists(log_dir):
        os.mkdir(log_dir)

    separator = "-" * 80
    log_path = os.path.join(log_dir, "Tejas%s.log" % (time.ctime()))
    log_path = log_path.replace(" ", "_").replace(":", "_")

    f = open(log_path, "w")
    f.write("Tejas Pandure Process Logger : %s\n" % time.ctime())
    f.write(separator + "\n")

    for proc in psutil.process_iter():
        try:
            pinfo = proc.as_dict(attrs=['pid', 'name', 'username'])
            pinfo['vms'] = proc.memory_info().vms / (1024 * 1024)
            listprocess.append(pinfo)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass

    for element in listprocess:
        f.write("%s\n" % element)

    f.close()
    print("Log file is successfully generated at location %s" % log_path)

    connected = is_connected()
    if connected:
        startTime = time.time()
        MailSender(log_path, time.ctime())
        endTime = time.time()
        print("Took %s seconds to send mail" % (endTime - startTime))
    else:
        print("There is no internet connection")

# Main Function
def main():
    print("----- Tejas Pandure by Piyush Khairnar -----")

    if len(argv) != 2:
        print("Error: Invalid number of arguments")
        print("Usage: ApplicationName Time_Interval")
        exit()

    if argv[1] == "-h" or argv[1] == "-H":
        print("This script is used to log record of running processes")
        exit()

    if argv[1] == "-u" or argv[1] == "-U":
        print("Usage: ApplicationName Time_Interval")
        exit()

    try:
        schedule.every(int(argv[1])).minutes.do(ProcessLog)
        while True:
            schedule.run_pending()
            time.sleep(1)

    except ValueError:
        print("Error: Invalid datatype of input")
    except Exception as E:
        print("Error: Invalid input", E)

if __name__ == "__main__":
    main()
