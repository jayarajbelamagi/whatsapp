from urlextract import URLExtract
from wordcloud import WordCloud
import pandas as pd
from collections import Counter
import emoji

extract = URLExtract()

def fetch_stats(selected_user,df):

    # Remove deleted, null, and group_notification messages
    df = df[~df['message'].str.lower().isin(['this message was deleted', 'null'])]
    df = df[df['user'] != 'group_notification']
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    # fetch the number of messages
    num_messages = df.shape[0]

    # fetch the total number of words
    words = []
    for message in df['message']:
        words.extend(message.split())

    # fetch number of media messages
    num_media_messages = df[df['message'] == '<Media omitted>\n'].shape[0]

    # fetch number of links shared
    links = []
    for message in df['message']:
        links.extend(extract.find_urls(message))

    return num_messages,len(words),num_media_messages,len(links)

def most_busy_users(df):
    df = df[df['user'] != 'group_notification']
    x = df['user'].value_counts().head()
    df_percent = round((df['user'].value_counts() / df.shape[0]) * 100, 2).reset_index().rename(
        columns={'index': 'name', 'user': 'percent'})
    return x,df_percent

def create_wordcloud(selected_user,df):
    with open('stop_hinglish.txt', 'r', encoding='utf-8') as f:
        stop_words = set(f.read().split())

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[(df['user'] != 'group_notification') &
              (~df['message'].str.lower().isin(['this message was deleted', 'null']))]
    temp = temp[temp['message'] != '<Media omitted>\n']

    def remove_stop_words(message):
        return " ".join([word for word in message.lower().split() if word not in stop_words])

    temp['message'] = temp['message'].astype(str).apply(remove_stop_words)
    wc = WordCloud(width=500, height=500, min_font_size=10, background_color='white')
    if not temp['message'].empty and temp['message'].str.strip().any():
        text = temp['message'].str.cat(sep=" ").strip()
        if text:
            return wc.generate(text)
    return None

def most_common_words(selected_user,df):
    with open('stop_hinglish.txt', 'r', encoding='utf-8') as f:
        stop_words = set(f.read().split())

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[(df['user'] != 'group_notification') &
              (~df['message'].str.lower().isin(['this message was deleted', 'null']))]
    temp = temp[temp['message'] != '<Media omitted>\n']

    words = []
    for message in temp['message']:
        for word in message.lower().split():
            if word not in stop_words:
                words.append(word)
    most_common_df = pd.DataFrame(Counter(words).most_common(20), columns=["word", "count"])
    return most_common_df

def emoji_helper(selected_user,df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    # Remove deleted, null, and group_notification messages
    df = df[(df['user'] != 'group_notification') &
            (~df['message'].str.lower().isin(['this message was deleted', 'null']))]
    emojis = []
    # Support both new and old emoji libraries
    if hasattr(emoji, 'EMOJI_DATA'):
        emoji_set = set(emoji.EMOJI_DATA.keys())
    elif hasattr(emoji, 'UNICODE_EMOJI'):
        # For older emoji versions
        unicode_emoji = emoji.UNICODE_EMOJI
        if isinstance(unicode_emoji, dict):
            emoji_set = set(unicode_emoji.keys())
        elif hasattr(unicode_emoji, 'en'):
            emoji_set = set(unicode_emoji.en.keys())
        else:
            emoji_set = set()
    else:
        emoji_set = set()
    for message in df['message']:
        emojis.extend([c for c in message if c in emoji_set])
    emoji_df = pd.DataFrame(Counter(emojis).most_common(len(Counter(emojis))), columns=["emoji", "count"])
    return emoji_df

def monthly_timeline(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()

    time = []
    for i in range(timeline.shape[0]):
        time.append(timeline['month'][i] + "-" + str(timeline['year'][i]))

    timeline['time'] = time

    return timeline

def daily_timeline(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    daily_timeline = df.groupby('only_date').count()['message'].reset_index()

    return daily_timeline

def week_activity_map(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['day_name'].value_counts()

def month_activity_map(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['month'].value_counts()

def activity_heatmap(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    user_heatmap = df.pivot_table(index='day_name', columns='period', values='message', aggfunc='count').fillna(0)

    return user_heatmap














