# -*- coding: utf-8 -*-
"""
Created on Sat Oct 25 12:32:27 2025

@author: Billy
"""

import requests 
import pandas as pd
import statsmodels.api as sm
import matplotlib.pyplot as plt 
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split
from sklearn import preprocessing
from sklearn.metrics import accuracy_score

base_team_stats = 'https://api.sportsdata.io/api/nfl/odds/json/TeamGameStats/'
base_player_stats = 'https://api.sportsdata.io/api/nfl/fantasy/json/PlayerGameStatsByWeek/'
#-----------------------------------------------------------------------------#
def obtain_weekly_data(nweek): 
    return convert_team_to_table(record_team_info('2024REG', nweek, 'c956462f3bb04a1a8f776cee8af8db5b'), nweek)

def record_team_info (season, week, Key):
    url = f"{base_team_stats}/{season}/{week}?key={Key}"
    response = requests.get(url)
    print(response)
    
    if response.status_code == 200: 
        nfl_team_data = response.json()
        return nfl_team_data
    else:
        print(f"Failed to recrieve data {response.status_code}")

def if_win (data, check):
    if check: 
        if data["Score"] > data["OpponentScore"]:
            outcome = 1
        else: 
            outcome = 0
    else:
        if data["OpponentScore"] > data["Score"]:
            outcome = 1
        else: 
            outcome = 0
    return outcome


def convert_team_to_table (data, nweek): 
   d = 0
   temp = []
   record = []
   for i in data:
       if i["Team"] not in record:
           temp.extend((i["Team"], i["Opponent"]))
       record.append(i["Opponent"])
   teams = sorted(temp)
   stats = list(data[0].keys()) 
   a = list(data[0].keys()) 
   for i in stats[:]: 
       if ('Opponent' + i) not in list(data[0].keys()) and i != 'Team' or i == 'TimeOfPossessionMinutes' or i == 'TimeOfPossessionSeconds' or "GoalToGo" in i:
           stats.remove(i)
           a.remove(i)
   for i in a[:]:
       if i in ['ExtraPointKickingAttempts', 'ExtraPointKickingConversions',
               'ExtraPointsHadBlocked', 'ExtraPointPassingConversions', 
               'ExtraPointPassingAttempts', 'ExtraPointRushingConversions',
               'ExtraPointRushingAttempts', 'FieldGoalAttempts', 'FieldGoalsMade'] or i in redundent: 
           a.remove(i)
   statsheet = pd.DataFrame(columns = ['Won', 'Week'] + a + 
                            ['ExtraPointPercentageKicking', 
                             'ExtraPointPercentagePassing', 
                             'ExtraPointPercentageRushing', 'FieldGoalPercentage'])
   
   for i in teams:
       Home = False
       for j in range(len(data)): 
           if data[j]['Team'] is i:
               Home = True
               break
           elif data[j]['Opponent'] is i:
               break
   
       b = []
       for z in statsheet:
           if Home:
               if z == 'Won':
                   b.append(if_win(data[j], Home))
                   
               elif z == 'Week':
                   b.append(nweek)
                   
               elif z == 'TimeOfPossession':
                   time = data[j][z].split(':')
                   time_in_min = int(time[0]) + (int(time[1])/60)
                   b.append(time_in_min)
                   
               elif z == 'ExtraPointPercentageKicking':
                   if data[j]['ExtraPointKickingAttempts'] != 0:
                       b.append(data[j]['ExtraPointKickingConversions'] / data[j]['ExtraPointKickingAttempts'])
                   else:
                       b.append(0)
                       
               elif z == 'ExtraPointPercentagePassing':
                   if data[j]['ExtraPointPassingAttempts'] != 0:
                       b.append(data[j]['ExtraPointPassingConversions'] / data[j]['ExtraPointPassingAttempts'])
                   else:
                       b.append(0)
               elif z == 'ExtraPointPercentageRushing':
                   if data[j]['ExtraPointRushingAttempts'] != 0:
                       b.append(data[j]['ExtraPointRushingConversions'] / data[j]['ExtraPointRushingAttempts'])
                   else:
                       b.append(0)
               elif z == 'FieldGoalPercentage':
                   if data[j]['FieldGoalAttempts'] != 0:
                       b.append(data[j]['FieldGoalsMade'] / data[j]['FieldGoalAttempts'])
                   else:
                       b.append(0)
                
               else:
                  b.append(data[j][z])
           
           else:
               
               if z == 'Team':
                  b.append(data[j]['Opponent'])
                
               elif z == 'Week':
                  b.append(nweek)
                    
               elif z == 'Won':
                   b.append(if_win(data[j], Home))
                   
               elif z == 'TimeOfPossession':
                   time = data[j][('Opponent' + z)].split(':')
                   time_in_min = int(time[0]) + (int(time[1])/60)
                   b.append(time_in_min)
                   
               elif z == 'ExtraPointPercentageKicking':
                   if data[j]['OpponentExtraPointKickingAttempts'] != 0:
                       b.append(data[j]['OpponentExtraPointKickingConversions'] / data[j]['OpponentExtraPointKickingAttempts'])
                   else:
                       b.append(0)
                       
               elif z == 'ExtraPointPercentagePassing':
                   if data[j]['OpponentExtraPointPassingAttempts'] != 0:
                       b.append(data[j]['OpponentExtraPointPassingConversions'] / data[j]['OpponentExtraPointPassingAttempts'])
                   else:
                       b.append(0)
               elif z == 'ExtraPointPercentageRushing':
                   if data[j]['OpponentExtraPointRushingAttempts'] != 0:
                       b.append(data[j]['OpponentExtraPointRushingConversions'] / data[j]['OpponentExtraPointRushingAttempts'])
                   else:
                       b.append(0)
               elif z == 'FieldGoalPercentage':
                   if data[j]['OpponentFieldGoalAttempts'] != 0:
                       b.append(data[j]['OpponentFieldGoalsMade'] / data[j]['OpponentFieldGoalAttempts'])
                   else:
                       b.append(0)   
               
               else:
                   b.append(data[j][('Opponent' + z)])
       statsheet.loc[d] =  b
       d = d + 1
   return statsheet
#-----------------------------------------------------------------------------#
def get_player_weekly_info (season, week, Key):
    url = f"{base_player_stats}/{season}/{week}?key={Key}"
    response = requests.get(url)
    print(response)
    
    if response.status_code == 200: 
        nfl_player_data = response.json()
        return nfl_player_data
    else:
        print(f"Failed to recrieve data {response.status_code}")

def if_player_won (data, team): 
    for i in range(len(data["Team"])):
        if data["Team"][i] == team:
            return data["Won"].iloc[i]

def convert_players_to_table (player_data, week): 
    d = 0
    measurables =  all_ + offense + defense + special
    players = pd.DataFrame(columns = measurables)
    for i in range(len(player_data)): 
        b = []
        for j in measurables:
            if j == 'Won':
               b.append(if_player_won(week, player_data[i]['Team'])) 
            else:
                b.append(player_data[i][j])
        players.loc[d] =  b
        d = d + 1
    return players

def record_player_info(NPweek,team_data): 
        temp = get_player_weekly_info('2024REG', NPweek, 'c956462f3bb04a1a8f776cee8af8db5b')
        return convert_players_to_table(temp, team_data) 

def obtain_positional_data(data, positions, trackers): 
    d = 0
    spreadsheet = pd.DataFrame(columns = trackers)
    for i in range(len(data)):
        if data["Played"][i] == 1:
            if data["Position"][i] in positions:
                stats = data.iloc[i]
                stats = stats.drop([e for e in stats.index if e not in trackers])
                spreadsheet.loc[d] = stats
                d = d + 1
    return spreadsheet
#----------------------------------------------------------------------------#
def position_regression_summary (data, check, strong):
   result = pd.concat(data, ignore_index=True) 
   if check:
       for i in strong:
           if i in result.columns.to_list():
               result = result.drop(i, axis=1)
   standardized_results = pd.DataFrame()
   for i in result: 
       temp = []
       if i not in ["Won", 'Team', 'Name', 'Position', 'Played', 'Week']:
           for j in range(len(result[i])):
               temp.append((result[i][j] - result[i].mean()) / result[i].std())
           standardized_results[i] = pd.Series(temp)

   y = result["Won"]
   standardized_results = sm.add_constant(standardized_results) 
   model = sm.OLS(y.astype(float), standardized_results)
   results = model.fit()
   print(results.summary()) 
   return results

def team_regression_summary (data, check, strong):
    team_result = pd.concat(data, ignore_index=True)
    if check:
        for i in strong:
            if i in team_result.columns.to_list():
                team_result = team_result.drop(i, axis=1)
    standardized_results = pd.DataFrame()
    for i in team_result: 
        temp = []
        if i not in ['Won', 'Team', 'Week']:
            for j in range(len(team_result[i])):
                temp.append((team_result[i][j] - team_result[i].mean()) / team_result[i].std())
            standardized_results[i] = pd.Series(temp)

    y = team_result["Won"]
    standardized_results = sm.add_constant(standardized_results) 
    model = sm.OLS(y, standardized_results)
    results = model.fit()
    print(results.summary())
    return results
#-----------------------------------------------------------------------------#
def prediction_data_lr (data, top_values):
    cpl = [0]
    cpw = [0]
    ipl = [0]
    ipw = [0]

    bar, cpl[0], cpw[0], ipl[0], ipw[0], everything = only_display(data, ['Nothing'], 0)


    passed = []
    variables = ['Nothing']
    accuracy_scores = [bar*100]
    std = ['-']
    mean = ['-']
    pla = [(cpl[0]/ (cpl[0] + ipw[0]))*100]
    pwa = [(cpw[0]/ (cpw[0] + ipl[0]))*100]

    for i in everything:
        passed.append([only_display(data, [i], bar), i])  

    for i in passed:
        if i[0] != 0:
            accuracy_scores.append(i[0][0]*100)
            cpl.append(i[0][1])
            cpw.append(i[0][2])
            ipl.append(i[0][3])
            ipw.append(i[0][4])
            variables.append(i[1])
            std.append(everything[i[1]].std())
            mean.append(everything[i[1]].mean())
            pla.append((i[0][1]/ (i[0][1] + i[0][4]))*100)
            pwa.append((i[0][2]/ (i[0][2] + i[0][3]))*100)
    lr_score = pd.DataFrame({'Variable Dropped':  variables,
                                  'Variable Standard Deviation': std,
                                  'Variable Mean': mean,
                                 'Accuracy Scores':  accuracy_scores, 
                                 'Predicted a Loss in a Loss':  cpl, 
                                 'Predicted a Win in a Loss':  ipw,
                                 '% Accuracy of Predicting a Loss': pla,
                                 'Predicted a Win in a Win':  cpw, 
                                 'Predicted a Loss in a Win':  ipl,
                                 '% Accuracy of Predicting a win': pwa})

    to_drop = []

    for i in range(1, len(lr_score)):
        if lr_score['Accuracy Scores'][i] > lr_score['Accuracy Scores'][0]:
            to_drop.append(lr_score['Variable Dropped'][i])

    for i in to_drop:
        everything = everything.drop([i], axis = 1)

    optimal = only_display(data, to_drop, 0)
    lr_score.loc[len(lr_score)] = ['Everything', '-', '-', optimal[0]*100, 
                                             optimal[1], optimal[4], 
                                             (optimal[1] / (optimal[1] + optimal[4])*100), 
                                             optimal[2], optimal[3], 
                                             (optimal[2] / (optimal[2] + optimal[3])*100)]
    correlation(everything,top_values)
    correlation(everything, list(lr_score['Variable Dropped'][1:len(lr_score)])) 
    return lr_score

def drop_test (y_test, y_pred):
    correct_predictions = [list(y_pred)[i].astype(int) for i in range(len(list(y_pred))) if list(y_pred)[i] == list(y_test['Won'])[i]]
    return correct_predictions.count(0), correct_predictions.count(1), (list(y_pred).count(0) - correct_predictions.count(0)), (list(y_pred).count(1) - correct_predictions.count(1))  
    
def only_display (data, factor, bench):
    everything, x_train_scaled, x_test_scaled, y_train, y_test = test_train(data, factor)
    
    x_train_scaled = sm.add_constant(x_train_scaled)
    x_test_scaled = sm.add_constant(x_test_scaled) 
    model = sm.OLS(y_train.astype(int), x_train_scaled)
    y_pred=model.fit().predict(x_test_scaled)
   
    for i in range(len(y_pred)):
        if y_pred[i] < 0.5:
            y_pred[i] = 0
        else: 
            y_pred[i] = 1
    accuracy = accuracy_score(y_test.astype(int), y_pred.astype(int))
    if accuracy != bench:
        cpl, cpw, ipl, ipw =  drop_test(y_test.astype(int), y_pred.astype(int))
        if bench == 0:
            return accuracy, cpl, cpw, ipl, ipw, everything
        else:
            return accuracy, cpl, cpw, ipl, ipw
    return 0

def test_train (data, factor):
    everything = pd.concat(data, ignore_index=True) 
    y_data=everything[["Won"]]
    for i in all_:
        if i in everything:
            everything = everything.drop([i], axis = 1)
    for i in factor:
        if i in everything:
            everything = everything.drop([i], axis = 1)
    x_data = everything
    x_train, x_test, y_train, y_test = train_test_split(x_data, y_data,
                                                        test_size=0.3, random_state=1)
    
    scaler = preprocessing.StandardScaler()
    scaler.fit(x_train)
    
    x_train_scaled = scaler.transform(x_train)
    x_test_scaled = scaler.transform(x_test)

    return everything, x_train_scaled, x_test_scaled, y_train, y_test 

def prediction_data_KNN (data):
    cpl = [0]
    cpw = [0]
    ipl = [0]
    ipw = [0]

    bar, cpl[0], cpw[0], ipl[0], ipw[0], everything = KNN_Analysis(data, ['Nothing'], 0)
    
    passed = []
    variables = ['Nothing']
    accuracy_scores = [bar*100]
    std = ['-']
    mean = ['-']
    pla = [(cpl[0]/ (cpl[0] + ipw[0]))*100]
    pwa = [(cpw[0]/ (cpw[0] + ipl[0]))*100]
    
    for i in everything:
        passed.append([KNN_Analysis(data, [i], bar), i])  

    for i in passed:
        if i[0] != 0:
            accuracy_scores.append(i[0][0]*100)
            cpl.append(i[0][1])
            cpw.append(i[0][2])
            ipl.append(i[0][3])
            ipw.append(i[0][4])
            variables.append(i[1])
            std.append(everything[i[1]].std())
            mean.append(everything[i[1]].mean())
            pla.append((i[0][1]/ (i[0][1] + i[0][4]))*100)
            pwa.append((i[0][2]/ (i[0][2] + i[0][3]))*100)
    
    KNN_score = pd.DataFrame({'Variable Dropped':  variables,
                                  'Variable Standard Deviation': std,
                                  'Variable Mean': mean,
                                 'Accuracy Scores':  accuracy_scores, 
                                 'Predicted a Loss in a Loss':  cpl, 
                                 'Predicted a Win in a Loss':  ipw,
                                 '% Accuracy of Predicting a Loss': pla,
                                 'Predicted a Win in a Win':  cpw, 
                                 'Predicted a Loss in a Win':  ipl,
                                 '% Accuracy of Predicting a win': pwa})

    to_drop = []

    for i in range(1, len(KNN_score)):
        if KNN_score['Accuracy Scores'][i] > KNN_score['Accuracy Scores'][0]:
            to_drop.append(KNN_score['Variable Dropped'][i])

    for i in to_drop:
        everything = everything.drop([i], axis = 1)

    optimal = KNN_Analysis(data, to_drop, 0)
    KNN_score.loc[len(KNN_score)] = ['Everything', '-', '-', optimal[0]*100, 
                                             optimal[1], optimal[4], 
                                             (optimal[1] / (optimal[1] + optimal[4])*100), 
                                             optimal[2], optimal[3], 
                                             (optimal[2] / (optimal[2] + optimal[3])*100)]
    
    correlation(everything, list(KNN_score['Variable Dropped'][1:len(KNN_score)])) 
    return KNN_score

def KNN_Analysis (data, factor, bench):
    temp = 0
    everything, x_train_scaled, x_test_scaled, y_train, y_test = test_train(data, factor)
    for i in range(1, 101):
        knn = KNeighborsClassifier(n_neighbors=i)
        
        knn.fit(X=x_train_scaled, y=y_train.values.ravel().astype(int))
        y_pred=knn.predict(x_test_scaled)
        
        if temp < accuracy_score(y_test.astype(int), y_pred):
            temp = accuracy_score(y_test.astype(int), y_pred)
            accuracy = accuracy_score(y_test.astype(int), y_pred)
            true_y_pred = y_pred
    if accuracy != bench:
        cpl, cpw, ipl, ipw = drop_test(y_test, true_y_pred)
        if bench == 0:
            return accuracy, cpl, cpw, ipl, ipw, everything
        else:
            return accuracy, cpl, cpw, ipl, ipw
    return 0
#-----------------------------------------------------------------------------#  
def get_description (data): 
    everything = pd.concat(data, ignore_index=True) 
    for i in top_team_values:
        if i in everything:
            print(everything[i].describe()) 
            print(everything[i].mean())
            print(everything[i].std())  
            
def correlation (data, keys): 
    for i in data:
        if i not in keys:
            data = data.drop([i], axis = 1)   
    my_matrix = data.corr().round(2)
    my_matrix.style.background_gradient()
#----------------------------------------------------------------------------#
all_ = ['Won', 'Team', 'Name', 'Position', 'Played', 'Week']
redundent = ['OffensivePlays', 'OffensiveYards', 'RushingAttempts', 'RushingYards', 
             'PassingAttempts', 'PassingCompletions', 'PassingYards', 
             'ThirdDownAttempts', 'ThirdDownConversions', 'FourthDownAttempts',
             'FourthDownConversions', 'Punts', 'PuntYards', 'Giveaways', 'Takeaways',
             'RedZoneAttempts', 'RedZoneConversions', 'RushingTouchdowns', 
             'PassingTouchdowns', 'FirstDownsByRushing', 'FirstDownsByPassing']

team_week1 = obtain_weekly_data(1)
team_week2 = obtain_weekly_data(2)
team_week3 = obtain_weekly_data(3)
team_week4 = obtain_weekly_data(4)
team_week5 = obtain_weekly_data(5)
team_week6 = obtain_weekly_data(6)
team_week7 = obtain_weekly_data(7)
team_week8 = obtain_weekly_data(8)
team_week9 = obtain_weekly_data(9)
team_week10 = obtain_weekly_data(10)
team_week11 = obtain_weekly_data(11)
team_week12 = obtain_weekly_data(12)
team_week13 = obtain_weekly_data(13)
team_week14 = obtain_weekly_data(14)
team_week15 = obtain_weekly_data(15)
team_week16 = obtain_weekly_data(16)
team_week17 = obtain_weekly_data(17)

team_frames = [team_week1, team_week2, team_week3, team_week4, team_week5, team_week6, 
          team_week7, team_week8, team_week9, team_week10, team_week11, team_week12, 
          team_week13, team_week14, team_week15, team_week16, team_week17]


everything, x_train_scaled, x_test_scaled, y_train, y_test = test_train(team_frames, 'NA')

x_train_scaled = sm.add_constant(x_train_scaled)
x_test_scaled = sm.add_constant(x_test_scaled) 
model = sm.OLS(y_train.astype(int), x_train_scaled)
y_pred=model.fit().predict(x_test_scaled)

tdp_values = []
for i in x_test_scaled:
    tdp_values.append(i[11])

plt.scatter(tdp_values, y_pred)
plt.xlabel("Touchdowns")
plt.ylabel("Predicted Win Value")
plt.title('Team Test Data')
plt.show()

plt.hist(tdp_values)
plt.xlabel("Scaled Testing Touchdown Data")
plt.ylabel("Occurances")
plt.show()

plt.hist(everything['Touchdowns'])
plt.xlabel("Raw Touchdown Data")
plt.ylabel("Occurances")
plt.show()

#22% of games were decided by less than 7 points
#Loseing teams scored 1.875 Touchdowns on average
#40% of all teams who had above the average lost

oyp_values = []
for i in x_test_scaled:
    oyp_values.append(i[10])

plt.scatter(oyp_values, y_pred)
plt.xlabel("OffensiveYardsPerPlay")
plt.ylabel("Predicted Win Value")
plt.title('Team Test Data')
plt.show()

plt.hist(oyp_values)
plt.xlabel("Scaled Testing OffensiveYardsPerPlay Data")
plt.ylabel("Occurances")
plt.show()

plt.hist(everything['OffensiveYardsPerPlay'])
plt.xlabel("Raw OffensiveYardsPerPlay Data")
plt.ylabel("Occurances")
plt.show()

tdp_values = []
for i in x_test_scaled:
    tdp_values.append(i[18])

plt.scatter(tdp_values, y_pred)
plt.xlabel("Third Pown Percentage")
plt.ylabel("Predicted Win Value")
plt.title('Team Test Data')
plt.show()

#5 yards was the losing average
#49% of all loses had above 5 yards
#40% of all teams who had above the average lost 

delete = False
team_regression_summary(team_frames, delete, ["NA"])

#0.1667 PassingYardsPerAttempt
#0.1135 Score
#0.1030 CompletionPercentage
#-0.1071 TimesSacked
#-0.1009 Touchdowns
#-0.1903 OffensiveYardsPerPlay 

#r^2 = 0.596 | adj r^2 = 0.562

top_team_values = ['PassingYardsPerAttempt', 'Score', 'CompletionPercentage', 
                   'TimesSacked',  'Touchdowns', 'OffensiveYardsPerPlay',
                   'ThirdDownPercentage']

get_description(team_frames)

delete = True
for i in top_team_values:
    team_regression_summary(team_frames, delete, [i])
    
#PassingYardsPerAttempt | r^2 = 0.595 | adj r^2 = 0.561 (Offense and Touchdown both decrease)
#Score | r^2 = 0.596 | adj r^2 = 0.562
#CompletionPercentage | r^2 = 0.594 | adj r^2 = 0.561 (Offense down Touchdowns up)
#TimesSacked | r^2 = 0.588 | adj r^2 = 0.554 (Offense and Touchdown both decrease)
#Touchdowns | r^2 = 0.594 | adj r^2 = 0.560 (Offense down)
#OffensiveYardsPerPlay | r^2 = 0.588 | adj r^2 = 0.554
   
team_regression_summary(team_frames, delete, top_team_values)

# All | r^2 = 0.566 | adj r^2 = 0.534

team_red_lr_score = prediction_data_lr(team_frames, top_team_values)
#-----------------------------------------------------------------------------#
defense = ['SoloTackles', 'AssistedTackles', 'TacklesForLoss', 'Sacks', 
           'SackYards', 'QuarterbackHits', 'PassesDefended', 'FumblesForced', 
           'FumblesRecovered', 'Interceptions', 
           'InterceptionReturnTouchdowns']

dlinem = ['SoloTackles', 'AssistedTackles', 'TacklesForLoss', 'Sacks', 
           'SackYards', 'QuarterbackHits', 'PassesDefended', 'FumblesForced', 
           'FumblesRecovered', 'Interceptions']

offense = ['PassingCompletionPercentage', 'PassingYardsPerAttempt', 
           'PassingYardsPerCompletion', 'PassingTouchdowns', 'PassingInterceptions', 
           'PassingRating', 'PassingLong','RushingYardsPerAttempt', 
           'RushingTouchdowns', 'RushingLong', 'Fumbles', 'FumblesLost', 
           'ReceivingTargets', 'ReceivingYardsPerReception', 
           'ReceivingTouchdowns', 'ReceivingLong']

special = ['FieldGoalsAttempted', 'FieldGoalsMade', 'ExtraPointsMade', 
           'ExtraPointsAttempted', 'FieldGoalsMade20to29', 
           'FieldGoalsMade30to39', 'FieldGoalsMade40to49', 'FieldGoalsMade50Plus']

dline = ['DL', 'DT', 'NT']
secondary = ['DB', 'CB', 'FS', 'S', 'SS']
rushing = ['FB', 'RB']
linebackers = ['ILB', 'LB', 'OLB']
kicker = ['K']
quarterback = ['QB']
receivers = ['WR', 'TE']

player_week1 = record_player_info(1, team_week1)

dline_week1 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week1 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week1 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week1 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week1 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week1 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week1 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week2 = record_player_info(1, team_week1)

dline_week2= obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week2 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week2 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week2 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week2 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week2 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week2 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week3 = record_player_info(1, team_week1)

dline_week3 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week3 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week3 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week3 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week3 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week3 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week3 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week4 = record_player_info(1, team_week1)

dline_week4 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week4 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week4 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week4 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week4 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week4 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week4 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week5 = record_player_info(1, team_week1)

dline_week5 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week5 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week5 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week5 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week5 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week5 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week5 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week6 = record_player_info(1, team_week1)

dline_week6 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week6 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week6 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week6 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week6 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week6 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week6 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week7 = record_player_info(1, team_week1)

dline_week7 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week7 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week7 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week7 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week7 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week7 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week7 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week8 = record_player_info(1, team_week1)

dline_week8 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week8 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week8 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week8 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week8 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week8 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week8 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week9 = record_player_info(1, team_week1)

dline_week9 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week9 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week9 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week9 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week9 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week9 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week9 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week10 = record_player_info(1, team_week1)

dline_week10 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week10 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week10 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week10 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week10 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week10 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week10 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week11 = record_player_info(1, team_week1)

dline_week11 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week11 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week11 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week11 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week11 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week11 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week11 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week12 = record_player_info(1, team_week1)

dline_week12 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week12 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week12 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week12 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week12 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week12 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week12 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week13 = record_player_info(1, team_week1)

dline_week13 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week13 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week13 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week13 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week13 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week13 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week13 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week14 = record_player_info(1, team_week1)

dline_week14 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week14 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week14 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week14 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week14 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week14 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week14 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week15 = record_player_info(1, team_week1)

dline_week15 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week15 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week15 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week15 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week15 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week15 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week15 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week16 = record_player_info(1, team_week1)

dline_week16 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week16 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week16 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week16 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week16 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week16 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week16 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))

player_week17 = record_player_info(1, team_week1)

dline_week17 = obtain_positional_data(player_week1, dline, (all_ + dlinem))
secondary_week17 = obtain_positional_data(player_week1, secondary, (all_ + defense))
rushing_week17 = obtain_positional_data(player_week1, rushing, (all_ + offense [7:16]))
linebackers_week17 = obtain_positional_data(player_week1, linebackers, (all_ + defense))
kickers_week17 = obtain_positional_data(player_week1, kicker, (all_ + special))
quarterbacks_week17 = obtain_positional_data(player_week1, quarterback, (all_ + offense[0:12]))
receivers_week17 = obtain_positional_data(player_week1, receivers, (all_ + offense[10:16]))
#-----------------------------------------------------------------------------#
dline_frames = [dline_week1, dline_week2, dline_week3, dline_week4, dline_week5, 
                dline_week6, dline_week7, dline_week8, dline_week9, dline_week10, 
                dline_week11, dline_week12, dline_week13, dline_week14, dline_week15, 
                dline_week16, dline_week17]

get_description(dline_frames)

delete = False
position_regression_summary(dline_frames, delete, ['NA'])

top_dline_values = ['QuarterbackHits', 'Sacks', 'AssistedTackles', 
                   'SackYards']

#top four values 
#0.0875 QuarterbackHits
#0.0769 Sacks
#-0.0612 AssistedTackles
#-0.0917 SackYards

#r^2 = 0.065 | adj r^2 = 0.061

delete = True
for i in top_dline_values:
    position_regression_summary(dline_frames, delete, [i])

#QuarterbackHits | r^2 = 0.047 | adj r^2 = 0.044
#Sacks | r^2 = 0.061 | adj r^2 = 0.058
#AssistedTackles | r^2 = 0.052 | adj r^2 = 0.049
#SoloTackles | r^2 = 0.058 | adj r^2 = 0.055

position_regression_summary(dline_frames, delete, top_dline_values)

# All | r^2 = 0.026 | adj r^2 = 0.023

dline_red_lr_score = prediction_data_lr(dline_frames, top_dline_values)
#-----------------------------------------------------------------------------#
secondary_frames = [secondary_week1, secondary_week2, secondary_week3, secondary_week4, 
                    secondary_week5, secondary_week6, secondary_week7, secondary_week8, 
                    secondary_week9, secondary_week10, secondary_week11, secondary_week12, 
                    secondary_week13, secondary_week14, secondary_week15, secondary_week16, 
                    secondary_week17]

everything, x_train_scaled, x_test_scaled, y_train, y_test = test_train(secondary_frames, 'NA')

x_train_scaled = sm.add_constant(x_train_scaled)
x_test_scaled = sm.add_constant(x_test_scaled) 
model = sm.OLS(y_train.astype(int), x_train_scaled)
y_pred=model.fit().predict(x_test_scaled)

tdp_values = []
for i in x_test_scaled:
    tdp_values.append(i[1])

plt.scatter(tdp_values, y_pred)
plt.xlabel("Solo Tackles")
plt.ylabel("Predicted Win Value")
plt.title('Secondary Test Data')
plt.show()

get_description(secondary_frames)

delete = False
position_regression_summary(secondary_frames, delete, ['NA'])

top_secondary_values = ['QuarterbackHits', 'Interceptions', 'FumblesForced', 
                   'SackYards', 'SoloTackles']

#top four values 
#0.1517 SackYards
#0.0596 Interceptions
#0.0553 FumblesForced
#-0.0972 QuarterbackHits

#r^2 = 0.087 | adj r^2 = 0.085

delete = True
for i in top_secondary_values:
    position_regression_summary(secondary_frames, delete, [i])

#QuarterbackHits | r^2 = 0.077 | adj r^2 = 0.075
#Interceptions | r^2 = 0.077 | adj r^2 = 0.075
#FumblesForced | r^2 = 0.075 | adj r^2 = 0.073
#SackYards | r^2 = 0.067 | adj r^2 = 0.065

position_regression_summary(secondary_frames, delete, top_secondary_values)
# All | r^2 = 0.034 | adj r^2 = 0.032

secondary_lr_score = prediction_data_lr(secondary_frames, top_secondary_values)
#----------------------------------------------------------------------------#
rushing_frames = [rushing_week1, rushing_week2, rushing_week3, rushing_week4, 
                  rushing_week5, rushing_week6, rushing_week7, rushing_week8, 
                  rushing_week9, rushing_week10, rushing_week11, rushing_week12, 
                  rushing_week13, rushing_week14, rushing_week15, rushing_week16, 
                  rushing_week17]

get_description(rushing_frames)

delete = False
position_regression_summary(rushing_frames, delete, ["NA"])

top_rushing_values = ['RushingLong', 'ReceivingLong', 'RushingYardsPerAttempt', 
                   'ReceivingTargets']

#top four values 
#0.1789 RushingLong
#0.1007 ReceivingLong
#-0.1394 RushingYardsPerAttempt
#-0.1828 ReceivingTargets

#r^2 = 0.134 | adj r^2 = 0.129

delete = True
for i in top_rushing_values:
    position_regression_summary(rushing_frames, delete, [i])

#RushingLong | r^2 = 0.096 | adj r^2 = 0.092
#ReceivingLong | r^2 = 0.129 | adj r^2 = 0.125
#RushingYardsPerAttempt | r^2 = 0.106 | adj r^2 = 0.102
#ReceivingTargets | r^2 = 0.088 | adj r^2 = 0.084

position_regression_summary(rushing_frames, delete, top_rushing_values)

# All | r^2 = 0.039 | adj r^2 = 0.036

rushing_lr_score = prediction_data_lr(rushing_frames, top_rushing_values)
#-----------------------------------------------------------------------------#
linebackers_frames = [linebackers_week1, linebackers_week2, linebackers_week3, 
                      linebackers_week4, linebackers_week5, linebackers_week6, 
                      linebackers_week7, linebackers_week8, linebackers_week9, 
                      linebackers_week10, linebackers_week11, linebackers_week12, 
                      linebackers_week13, linebackers_week14, linebackers_week15, 
                      linebackers_week16, linebackers_week17]

get_description(linebackers_frames)

delete = False
position_regression_summary(linebackers_frames, delete, ["NA"])

top_linebacker_values = ['Sacks', 'AssistedTackles', 'SackYards']

#top three values 
#0.2240 Sacks
#-0.0730 AssistedTackles
#-0.1067 SackYards

#r^2 = 0.087 | adj r^2 = 0.085

delete = True
for i in top_linebacker_values:
    position_regression_summary(linebackers_frames, delete, [i])

#Sacks | r^2 = 0.060 | adj r^2 = 0.058
#AssistedTackles | r^2 = 0.074 | adj r^2 = 0.072
#SackYards | r^2 = 0.080 | adj r^2 = 0.077

position_regression_summary(linebackers_frames, delete, top_linebacker_values)

# All | r^2 = 0.080 | adj r^2 = 0.077

linebackers_lr_score = prediction_data_lr(linebackers_frames, top_linebacker_values)
#-----------------------------------------------------------------------------#
kickers_frames = [kickers_week1, kickers_week2, kickers_week3, kickers_week4, 
                  kickers_week5, kickers_week6, kickers_week7, kickers_week8, 
                  kickers_week9, kickers_week10, kickers_week11, kickers_week12, 
                  kickers_week13, kickers_week14, kickers_week15, kickers_week16, 
                  kickers_week17]

get_description(kickers_frames)

delete = False
position_regression_summary(kickers_frames, delete, ["NA"])

top_kicker_values = ['FieldGoalsMade', 'FieldGoalsMade50Plus', 'FieldGoalsMade30to39', 
                   'FieldGoalsAttempted']

#top four values 
#0.2651 FieldGoalsMade
#0.2599 FieldGoalsMade50Plus
#0.1708 FieldGoalsMade30to39
#-0.2204 FieldGoalsAttempted

#r^2 = 0.562 | adj r^2 = 0.557

delete = True
for i in top_kicker_values:
    position_regression_summary(kickers_frames, delete, [i])

#FieldGoalsMade | r^2 = 0.562 | adj r^2 = 0.557
#FieldGoalsMade50Plus | r^2 = 0.562 | adj r^2 = 0.557
#FieldGoalsMade30to39 | r^2 = 0.562 | adj r^2 = 0.557
#FieldGoalsAttempted | r^2 = 0.544 | adj r^2 = 0.540

position_regression_summary(kickers_frames, delete, top_kicker_values)

# All | r^2 = 0.245 | adj r^2 = 0.241

kicker_lr_score = prediction_data_lr(kickers_frames, top_kicker_values)
#----------------------------------------------------------------------------#
quarterbacks_frames = [quarterbacks_week1, quarterbacks_week2, quarterbacks_week3, 
                       quarterbacks_week4, quarterbacks_week5, quarterbacks_week6, 
                       quarterbacks_week7, quarterbacks_week8, quarterbacks_week9, 
                       quarterbacks_week10, quarterbacks_week11, quarterbacks_week12, 
                       quarterbacks_week13, quarterbacks_week14, quarterbacks_week15, 
                       quarterbacks_week16, quarterbacks_week17]
    

get_description(quarterbacks_frames)

delete = False
position_regression_summary(quarterbacks_frames, delete, ["NA"])

top_quarterback_values = ['PassingYardsPerAttempt', 'RushingLong', 'PassingRating', 
                   'PassingYardsPerCompletion']

#top four values 
#1.0923 PassingYardsPerAttempt
#0.1793 RushingLong
#-0.3376 PassingRating
#-0.7115 PassingYardsPerCompletion

#r^2 = 0.355 | adj r^2 = 0.344

delete = True
for i in top_quarterback_values:
    position_regression_summary(quarterbacks_frames, delete, [i])
        
#PassingYardsPerAttempt | r^2 = 0.233 | adj r^2 = 0.221
#RushingLong | r^2 = 0.322 | adj r^2 = 0.311
#PassingRating | r^2 = 0.329 | adj r^2 = 0.319
#PassingYardsPerCompletion | r^2 = 0.259 | adj r^2 = 0.247

position_regression_summary(quarterbacks_frames, delete, top_quarterback_values)

# All | r^2 = 0.189 | adj r^2 = 0.180

quarterback_lr_score = prediction_data_lr(quarterbacks_frames, top_quarterback_values)
#-----------------------------------------------------------------------------#
receivers_frames = [receivers_week1, receivers_week2, receivers_week3, receivers_week4, 
                    receivers_week5, receivers_week6, receivers_week7, receivers_week8, 
                    receivers_week9, receivers_week10, receivers_week11, receivers_week12, 
                    receivers_week13, receivers_week14, receivers_week15, receivers_week16, 
                    receivers_week17]

get_description(receivers_frames)

delete = False
position_regression_summary(receivers_frames, delete, ["NA"])

top_receiver_values = ['ReceivingLong', 'FumblesLost', 'ReceivingTargets']

#top three values 
#0.0919 ReceivingLong
#-0.0622 FumblesLost
#-0.0863 ReceivingTargets

#r^2 = 0.034 | adj r^2 = 0.033

delete = True
for i in top_receiver_values:
    position_regression_summary(receivers_frames, delete, [i])

#ReceivingLong | r^2 = 0.028 | adj r^2 = 0.027
#FumblesLost | r^2 = 0.023 | adj r^2 = 0.022
#ReceivingTargets | r^2 = 0.017 | adj r^2 = 0.016

position_regression_summary(receivers_frames, delete, top_receiver_values)

# All | r^2 = 0.006 | adj r^2 = 0.005

receiver_lr_score = prediction_data_lr(receivers_frames, top_receiver_values) 
#----------------------------------------------------------------------------#
team_KNN_score = prediction_data_KNN(team_frames)
dline_KNN_score = prediction_data_KNN(dline_frames)
secondary_KNN_score = prediction_data_KNN(secondary_frames)
rushing_KNN_score = prediction_data_KNN(rushing_frames)
quarterback_KNN_score = prediction_data_KNN(quarterbacks_frames)
linebacker_KNN_score = prediction_data_KNN(linebackers_frames)
kicker_KNN_score = prediction_data_KNN(kickers_frames)
receiver_KNN_score = prediction_data_KNN(receivers_frames)