import re
import pandas as pd

def preprocess(data):
    pattern = r'\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}\u202f?[APMapm]{2}\s-\s|\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}\s-\s'

    messages = re.split(pattern, data)[1:]
    dates = re.findall(pattern, data)

    if not messages or not dates or len(messages) != len(dates):
        raise ValueError("Could not parse the chat file. Please check the format or try exporting the chat again.\nSample line expected: 12/08/21, 8:40\u202fpm - Name: Message")

    df = pd.DataFrame({'user_message': messages, 'message_date': dates})
    # Try to parse with and without AM/PM and with/without \u202f (narrow no-break space)
    try:
        df['message_date'] = pd.to_datetime(df['message_date'], format='%d/%m/%y, %I:%M\u202f%p - ')
    except Exception:
        try:
            df['message_date'] = pd.to_datetime(df['message_date'], format='%d/%m/%y, %H:%M - ')
        except Exception:
            try:
                df['message_date'] = pd.to_datetime(df['message_date'], format='%d/%m/%Y, %I:%M\u202f%p - ')
            except Exception:
                try:
                    df['message_date'] = pd.to_datetime(df['message_date'], format='%d/%m/%Y, %H:%M - ')
                except Exception:
                    df['message_date'] = pd.to_datetime(df['message_date'], errors='coerce')

    df.rename(columns={'message_date': 'date'}, inplace=True)

    users = []
    messages_clean = []
    for message in df['user_message']:
        entry = re.split('([\w\W]+?):\s', message)
        if entry[1:]:  # user name
            users.append(entry[1])
            messages_clean.append(" ".join(entry[2:]))
        else:
            users.append('group_notification')
            messages_clean.append(entry[0])

    df['user'] = users
    df['message'] = messages_clean
    df.drop(columns=['user_message'], inplace=True)

    # Remove rows with invalid dates
    df = df.dropna(subset=['date'])
    if df.empty:
        raise ValueError("No valid messages found after parsing. Please check your chat file format.")

    df['only_date'] = df['date'].dt.date
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['day_name'] = df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute

    period = []
    for hour in df[['day_name', 'hour']]['hour']:
        if hour == 23:
            period.append(str(hour) + "-" + str('00'))
        elif hour == 0:
            period.append(str('00') + "-" + str(hour + 1))
        else:
            period.append(str(hour) + "-" + str(hour + 1))

    df['period'] = period

    return df