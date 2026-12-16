      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Test Aster authentication
        run: python -u aster_auth_test.py

      - name: Verify Aster account
        env:
          ASTER_USER_ADDRESS: ${{ secrets.ASTER_USER_ADDRESS }}
          ASTER_AGENT_ADDRESS: ${{ secrets.ASTER_AGENT_ADDRESS }}
          ASTER_AGENT_PRIVATE_KEY: ${{ secrets.ASTER_AGENT_PRIVATE_KEY }}
        run: python -u aster_account_check.py
