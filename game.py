from flask import Flask, render_template, request, jsonify
import random

app = Flask(__name__)

class WordleGame:
    def __init__(self):
        self.words = self.load_words()
        self.secret_word = ""
        self.attempts = []
    
    def load_words(self):
        try:
            with open('words.txt', 'r') as f:
                return [word.strip().upper() for word in f.readlines() if len(word.strip()) == 5]
        except FileNotFoundError:
            # Fallback word list if words.txt doesn't exist
            return ["APPLE", "BRAVE", "CLIMB", "DREAM", "EARTH", "FLAME", "GRAPE", "HOUSE", "IGLOO", "JUICE",
                   "LIGHT", "MAGIC", "NIGHT", "OCEAN", "PIANO", "QUEEN", "RIVER", "SOUND", "TABLE", "VOICE"]
    
    def start_new_game(self):
        self.secret_word = random.choice(self.words)
        self.attempts = []
        print(f"New game started! Secret word: {self.secret_word}")  # For debugging
        return self.secret_word
    
    def check_guess(self, guess, secret):
        guess = guess.upper().strip()
        
        # Validate guess
        if len(guess) != 5:
            return {'valid': False, 'message': 'Word must be 5 letters'}
        
        if guess not in self.words:
            return {'valid': False, 'message': 'Not in word list'}
        
        # Generate feedback
        feedback = self.generate_feedback(guess, secret)
        self.attempts.append({'guess': guess, 'feedback': feedback})
        
        won = (guess == secret)
        game_over = won or (len(self.attempts) >= 6)
        
        return {
            'valid': True,
            'feedback': feedback,
            'won': won,
            'game_over': game_over,
            'attempts_count': len(self.attempts)
        }
    
    def generate_feedback(self, guess, secret):
        feedback = [''] * 5
        secret_list = list(secret)
        guess_list = list(guess)
        
        # First pass: find correct letters (green)
        for i in range(5):
            if guess_list[i] == secret_list[i]:
                feedback[i] = 'G'
                secret_list[i] = None  # Mark as used
                guess_list[i] = None   # Mark as processed
        
        # Second pass: find present letters (yellow)
        for i in range(5):
            if guess_list[i] is not None:  # Not yet processed
                if guess_list[i] in secret_list:
                    feedback[i] = 'Y'
                    # Find and mark the first occurrence in secret
                    for j in range(5):
                        if secret_list[j] == guess_list[i]:
                            secret_list[j] = None
                            break
                else:
                    feedback[i] = 'X'  # Not in word
        
        return ''.join(feedback)

# Initialize game
game_manager = WordleGame()

@app.route('/')
def home():
    return render_template('game.html')

@app.route('/new_game', methods=['POST'])
def new_game():
    secret_word = game_manager.start_new_game()
    return jsonify({'secret_word': secret_word})

@app.route('/check_guess', methods=['POST'])
def check_guess():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'valid': False, 'message': 'No data received'})
        
        guess = data.get('guess', '')
        secret = data.get('secret', '')
        
        print(f"Received guess: {guess} for secret: {secret}")  # Debug
        
        result = game_manager.check_guess(guess, secret)
        return jsonify(result)
        
    except Exception as e:
        print(f"Error in check_guess: {e}")
        return jsonify({'valid': False, 'message': f'Server error: {str(e)}'})

@app.route('/test')
def test():
    return jsonify({"status": "success", "message": "Backend is working!"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)